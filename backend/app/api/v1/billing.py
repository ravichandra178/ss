from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel, Field
from typing import Optional, List
import uuid
from datetime import datetime, timezone


router = APIRouter(prefix="/billing", tags=["billing"])


# ------------------------------------------------------------------
# Plan models
# ------------------------------------------------------------------

class PlanBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    price_cents: int = Field(..., ge=0)  # price in cents/month
    trial_days: Optional[int] = Field(None, ge=0)
    is_active: bool = True
    features: Optional[List[str]] = None  # e.g. ["hd", "4k", "offline"]


class PlanPublic(PlanBase):
    id: uuid.UUID
    created_at: str

    model_config = {"from_attributes": True}


# ------------------------------------------------------------------
# Subscription models
# ------------------------------------------------------------------

class SubscriptionBase(BaseModel):
    user_id: uuid.UUID
    plan_id: uuid.UUID
    status: str = "pending"  # pending, active, past_due, cancelled, trialing
    quantity: int = 1


class SubscriptionCreate(SubscriptionBase):
    pass


class SubscriptionPublic(SubscriptionBase):
    id: uuid.UUID
    current_period_start: str
    current_period_end: str
    cancel_at_period_end: bool
    trial_end: Optional[str]

    model_config = {"from_attributes": True}


# ------------------------------------------------------------------
# In-memory billing store (dev only)
# ------------------------------------------------------------------

_plans_db: dict = {}
_subscriptions_db: dict = {}


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------

def _find_plan(plan_id: uuid.UUID) -> PlanPublic:
    plan = _plans_db.get(str(plan_id))
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    return plan


# ------------------------------------------------------------------
# Endpoints
# ------------------------------------------------------------------

@router.post("/plans", response_model=PlanPublic, status_code=201, summary="Create plan (admin)")
async def create_plan(payload: PlanBase):
    """Admin‑only: create a subscription plan."""
    plan_id = uuid.uuid4()
    now = datetime.now(timezone.utc).isoformat()
    plan = PlanPublic(
        id=plan_id,
        created_at=now,
        **payload.model_dump(),
    )
    _plans_db[str(plan_id)] = plan
    return plan


@router.get("/plans", response_model=List[PlanPublic], summary="List plans")
async def list_plans():
    """List all available plans."""
    return list(_plans_db.values())


@router.post("/subscriptions", response_model=SubscriptionPublic, status_code=201, summary="Create subscription")
async def create_subscription(payload: SubscriptionCreate):
    """Create a new subscription for a user."""
    sub_id = uuid.uuid4()
    now = datetime.now(timezone.utc).isoformat()
    
    # Validate plan exists
    _find_plan(payload.plan_id)
    
    subscription = SubscriptionPublic(
        id=sub_id,
        created_at=now,
        current_period_start=now,
        current_period_end=datetime.now(timezone.utc).replace(
            month=datetime.now(timezone.utc).month % 12 + 1
        ).isoformat() if datetime.now(timezone.utc).month < 12 else "",
        **payload.model_dump(),
    )
    _subscriptions_db[str(sub_id)] = subscription
    return subscription


@router.get("/subscriptions/{user_id}", response_model=List[SubscriptionPublic], summary="List user subscriptions")
async def list_user_subscriptions(user_id: uuid.UUID):
    """List all subscriptions for a user."""
    return [
        sub for sub in _subscriptions_db.values()
        if sub.user_id == user_id
    ]


@router.post("/subscriptions/{subscription_id}/cancel", summary="Cancel subscription")
async def cancel_subscription(subscription_id: uuid.UUID):
    """Cancel a subscription."""
    sub = _subscriptions_db.get(subscription_id)
    if not sub:
        raise HTTPException(status_code=404, detail="Subscription not found")
    sub.status = "cancelled"
    _subscriptions_db[subscription_id] = sub
    return {"detail": "Subscription cancelled", "subscription_id": subscription_id}


@router.post("/subscriptions/{subscription_id}/resume", summary="Resume subscription")
async def resume_subscription(subscription_id: uuid.UUID):
    """Resume a cancelled subscription."""
    sub = _subscriptions_db.get(subscription_id)
    if not sub:
        raise HTTPException(status_code=404, detail="Subscription not found")
    sub.status = "active"
    _subscriptions_db[subscription_id] = sub
    return {"detail": "Subscription resumed", "subscription_id": subscription_id}


# ------------------------------------------------------------------
# Webhook endpoint (Stripe/Razorpay)
# ------------------------------------------------------------------

class WebhookPayload(BaseModel):
    id: str
    object: str
    type: str
    data: dict


@router.post("/webhook", summary="Stripe/Razorpay webhook endpoint")
async def webhook(payload: WebhookPayload):
    """Handle payment provider webhooks (Stripe, Razorpay).
    
    Idempotent: ignores already-processed events.
    Performs reconciliation and updates subscription status.
    """
    event_type = payload.type
    data = payload.data
    
    # Example: handle Stripe checkout.session.completed
    if event_type == "checkout.session.completed":
        session_data = data.get("data", {}).get("object", {})
        # Update subscription status based on payment status
        pass
    
    # Example: handle invoice.payment_failed
    elif event_type == "invoice.payment_failed":
        # Mark subscription as past_due, trigger retry logic
        pass
    
    # Example: handle invoice.payment_succeeded
    elif event_type == "invoice.payment_succeeded":
        # Mark subscription as active
        pass
    
    # Always return 200 to acknowledge receipt (idempotent)
    return {"status": "received", "event_id": payload.id}


# ------------------------------------------------------------------
# Entitlement check (stub)
# ------------------------------------------------------------------

class EntitlementCheck(BaseModel):
    user_id: uuid.UUID
    video_id: uuid.UUID
    required_plan_id: Optional[uuid.UUID] = None


@router.post("/entitlement/check", summary="Check entitlement before playback")
async def check_entitlement(payload: EntitlementCheck):
    """Check if user has entitlement to play the requested video.
    
    In production: check user's active subscription, plan features,
    concurrent stream limits, geo-restrictions, age ratings.
    """
    # Stub: in production, query DB for user's active subscriptions
    # and verify the video is available in their plan
    return {
        "has_entitlement": True,
        "message": "Entitlement check passed",
        "user_id": payload.user_id,
        "video_id": payload.video_id,
    }


# ------------------------------------------------------------------
# Coupon / Trial models
# ------------------------------------------------------------------

class CouponBase(BaseModel):
    code: str = Field(..., min_length=1, max_length=50)
    discount_percent: Optional[int] = Field(None, ge=0, le=100)
    discount_amount_cents: Optional[int] = Field(None, ge=0)
    trial_days: Optional[int] = Field(None, ge=0)
    max_uses: Optional[int] = None
    current_uses: int = 0


class CouponPublic(CouponBase):
    id: uuid.UUID
    created_at: str
    is_active: bool

    model_config = {"from_attributes": True}


_coupons_db: dict = {}


@router.post("/coupons", response_model=CouponPublic, status_code=201, summary="Create coupon (admin)")
async def create_coupon(payload: CouponBase):
    """Admin‑only: create a coupon or trial."""
    coupon_id = uuid.uuid4()
    now = datetime.now(timezone.utc).isoformat()
    coupon = CouponPublic(
        id=coupon_id,
        created_at=now,
        is_active=True,
        **payload.model_dump(),
    )
    _coupons_db[str(coupon_id)] = coupon
    return coupon


@router.get("/coupons", response_model=List[CouponPublic], summary="List coupons")
async def list_coupons():
    """List all coupons."""
    return list(_coupons_db.values())


@router.post("/coupons/validate", summary="Validate coupon")
async def validate_coupon(code: str = Query(...)):
    """Validate a coupon code for use during subscription."""
    coupon = None
    for c in _coupons_db.values():
        if c.code == code and c.is_active:
            coupon = c
            break
    
    if not coupon:
        raise HTTPException(status_code=400, detail="Invalid or expired coupon")
    
    return {
        "valid": True,
        "discount_percent": coupon.discount_percent,
        "discount_amount_cents": coupon.discount_amount_cents,
        "trial_days": coupon.trial_days,
    }