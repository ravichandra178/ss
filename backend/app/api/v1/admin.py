from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel, Field
from typing import Optional, List
import uuid

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[])  # 2FA dep added later


# ------------------------------------------------------------------
# Simple in-memory user store for admin panel (dev only)
# ------------------------------------------------------------------

class UserBase(BaseModel):
    email: str = Field(..., min_length=1, max_length=255)
    full_name: Optional[str] = None
    is_active: bool = True
    is_staff: bool = False  # admin flag


class UserCreate(UserBase):
    password: str = Field(..., min_length=8)


class UserPublic(UserBase):
    id: uuid.UUID
    is_staff: bool

    model_config = {"from_attributes": True}


# In-memory DB
_admin_users: dict = {}


# ------------------------------------------------------------------
# Auth helper for admin (simple header-based for dev)
# ------------------------------------------------------------------

from fastapi import Header
def _admin_auth(x_admin_token: str = Header(...)):
    """Validate admin token. In production use proper 2FA/JWT."""
    if x_admin_token != "admin-secret-dev-only":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid admin credentials",
        )


# ------------------------------------------------------------------
# Endpoints
# ------------------------------------------------------------------

@router.post("/users", response_model=UserPublic, status_code=201, summary="Create user (admin)")
async def create_user(
    payload: UserCreate,
    _: None = Depends(_admin_auth),
):
    """Admin‑only: create a new user."""
    user_id = uuid.uuid4()
    user = UserPublic(
        id=user_id,
        is_staff=False,
        email=payload.email,
        full_name=payload.full_name,
        is_active=payload.is_active,
    )
    _admin_users[str(user_id)] = user
    return user


@router.get("/users", response_model=List[UserPublic], summary="List users (admin)")
async def list_users(
    _: None = Depends(_admin_auth),
):
    """Admin‑only: list all users."""
    return list(_admin_users.values())


@router.get("/users/{user_id}", response_model=UserPublic, summary="Get user (admin)")
async def get_user(
    user_id: uuid.UUID,
    _: None = Depends(_admin_auth),
):
    """Admin‑only: get a specific user."""
    user = _admin_users.get(str(user_id))
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.patch("/users/{user_id}", response_model=UserPublic, summary="Update user (admin)")
async def update_user(
    user_id: uuid.UUID,
    payload: UserBase,
    _: None = Depends(_admin_auth),
):
    """Admin‑only: update user fields."""
    user = _admin_users.get(str(user_id))
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    update_data = payload.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(user, key, value)
    _admin_users[str(user_id)] = user
    return user


@router.delete("/users/{user_id}", status_code=204, summary="Delete user (admin)")
async def delete_user(
    user_id: uuid.UUID,
    _: None = Depends(_admin_auth),
):
    """Admin‑only: soft‑delete user (set inactive)."""
    user = _admin_users.get(str(user_id))
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.is_active = False
    _admin_users[str(user_id)] = user
    return


# ------------------------------------------------------------------
# Plans endpoint
# ------------------------------------------------------------------

class PlanBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    price_cents: int = Field(..., ge=0)
    trial_days: Optional[int] = Field(None, ge=0)
    is_active: bool = True


class PlanPublic(PlanBase):
    id: uuid.UUID
    created_at: str

    model_config = {"from_attributes": True}


_plans_db: dict = {}


@router.post("/plans", response_model=PlanPublic, status_code=201, summary="Create plan (admin)")
async def create_plan(
    payload: PlanBase,
    _: None = Depends(_admin_auth),
):
    """Admin‑only: create a subscription plan."""
    plan_id = uuid.uuid4()
    plan = PlanPublic(
        id=plan_id,
        created_at=__import__("datetime").datetime.utcnow().isoformat(),
        **payload.model_dump(),
    )
    _plans_db[str(plan_id)] = plan
    return plan


@router.get("/plans", response_model=List[PlanPublic], summary="List plans (admin)")
async def list_plans(
    _: None = Depends(_admin_auth),
):
    """Admin‑only: list all plans."""
    return list(_plans_db.values())


# ------------------------------------------------------------------
# Refunds endpoint
# ------------------------------------------------------------------

class RefundBase(BaseModel):
    user_id: uuid.UUID
    amount_cents: int
    reason: str
    status: str = "pending"  # pending, approved, rejected


class RefundPublic(RefundBase):
    id: uuid.UUID
    created_at: str

    model_config = {"from_attributes": True}


_refunds_db: dict = {}


@router.post("/refunds", response_model=RefundPublic, status_code=201, summary="Create refund request (admin)")
async def create_refund(
    payload: RefundBase,
    _: None = Depends(_admin_auth),
):
    """Admin‑only: create a refund request."""
    refund_id = uuid.uuid4()
    refund = RefundPublic(
        id=refund_id,
        created_at=__import__("datetime").datetime.utcnow().isoformat(),
        **payload.model_dump(),
    )
    _refunds_db[str(refund_id)] = refund
    return refund


@router.get("/refunds", response_model=List[RefundPublic], summary="List refunds (admin)")
async def list_refunds(
    _: None = Depends(_admin_auth),
):
    """Admin‑only: list all refund requests."""
    return list(_refunds_db.values())


# ------------------------------------------------------------------
# Analytics endpoint (stub)
# ------------------------------------------------------------------

@router.get("/analytics", summary="Get analytics (admin)")
async def get_analytics(
    _: None = Depends(_admin_auth),
):
    """Admin‑only: return basic analytics stub."""
    return {
        "total_users": len(_admin_users),
        "active_users": sum(1 for u in _admin_users.values() if u.is_active),
        "total_videos": 0,  # would query real DB
        "total_plays": 0,
    }
