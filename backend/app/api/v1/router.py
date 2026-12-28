from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile, status
from fastapi.responses import JSONResponse, StreamingResponse
from .brand import _require_admin
from .brand import BrandPatch
from typing import Optional
import uuid

api_router = APIRouter(tags=["v1"])

# Health check
@api_router.get("/health", include_in_schema=False)
async def health():
    return {"status": "ok"}

# ------------------------------
# Auth endpoints (mounted under /auth)
# ------------------------------
@api_router.post("/auth/send-otp", status_code=202, summary="Send OTP")
async def send_otp():
    return JSONResponse(status_code=202, content={"detail": "OTP sent"})

@api_router.post("/auth/verify-otp", summary="Verify OTP")
async def verify_otp():
    return JSONResponse(status_code=200, content={"detail": "OTP verified"})

@api_router.get("/auth/google", include_in_schema=False, summary="Google OAuth init")
async def google_login():
    return JSONResponse(status_code=307, headers={"Location": "https://accounts.google.com/"})

@api_router.get("/auth/google/callback", include_in_schema=False, summary="Google OAuth callback")
async def google_callback():
    return JSONResponse(status_code=200, content={"detail": "Google callback"})

# ------------------------------
# Brand endpoints (mounted under /brand)
# ------------------------------
@api_router.get("/brand", summary="Get brand settings")
async def get_brand():
    from app.api.v1.brand import get_brand as _get_brand
    return await _get_brand()

@api_router.patch(
    "/brand",
    summary="Update brand (admin)",
    dependencies=[Depends(_require_admin)],
)
async def patch_brand(payload: BrandPatch):
    from app.api.v1.brand import patch_brand as _patch
    return await _patch(payload, _admin=None)

@api_router.post(
    "/brand/reset",
    summary="Reset brand (admin)",
    dependencies=[Depends(_require_admin)],
)
async def reset_brand():
    from app.api.v1.brand import reset_brand as _reset
    return await _reset(_admin=None)

# ------------------------------
# Catalog endpoints (mounted under /catalog)
# ------------------------------
from app.api.v1 import catalog as catalog_mod

@api_router.post(
    "/catalog",
    status_code=201,
    summary="Create video (admin)",
    dependencies=[Depends(_require_admin)],
)
async def create_video(payload: catalog_mod.VideoCreate):
    from app.api.v1.catalog import create_video as _create
    return await _create(payload)


@api_router.post(
    "/catalog/upload",
    status_code=201,
    summary="Upload and publish video (admin)",
    dependencies=[Depends(_require_admin)],
)
async def upload_catalog_video(
    file: UploadFile = File(...),
    title: str = Form(...),
    description: Optional[str] = Form(None),
    duration: Optional[float] = Form(None),
    release_year: Optional[int] = Form(None),
    rating: Optional[str] = Form(None),
    genre: Optional[str] = Form(None),
    thumbnail_url: Optional[str] = Form(None),
    video_id: Optional[uuid.UUID] = Form(None),
):
    payload = catalog_mod.VideoCreate(
        title=title,
        description=description,
        duration=duration,
        release_year=release_year,
        rating=rating,
        genre=genre,
        thumbnail_url=thumbnail_url,
    )
    return await catalog_mod.upload_video_file(payload, file, video_id)


@api_router.get(
    "/catalog/media/{object_key:path}",
    summary="Stream uploaded video",
    include_in_schema=False,
)
async def stream_catalog_video(object_key: str, request: Request):
    result = catalog_mod.get_video_object(object_key, request.headers.get("range"))

    def stream_chunks():
        body = result["body"]
        try:
            yield from body.iter_chunks(chunk_size=1024 * 1024)
        finally:
            body.close()

    return StreamingResponse(
        stream_chunks(),
        status_code=result["status_code"],
        media_type=result["content_type"],
        headers=result["headers"],
    )


@api_router.get("/catalog", summary="List videos")
async def list_videos():
    from app.api.v1.catalog import list_videos as _list
    return await _list()


@api_router.get("/catalog/{video_id}", summary="Get video details")
async def get_video(video_id):
    from app.api.v1.catalog import _videos_db as _db
    video = _db.get(str(video_id))
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    return video


@api_router.patch(
    "/catalog/{video_id}",
    summary="Update video (admin)",
    dependencies=[Depends(_require_admin)],
)
async def update_video(video_id: uuid.UUID, payload: catalog_mod.VideoCreate):
    from app.api.v1.catalog import _videos_db

    existing = _videos_db.get(str(video_id))
    if not existing:
        raise HTTPException(status_code=404, detail="Video not found")

    updated = existing.model_copy(update=payload.model_dump())
    _videos_db[str(video_id)] = updated
    return updated

# ------------------------------
# Admin endpoints (mounted under /admin)
# ------------------------------
from app.api.v1 import admin as admin_mod

@api_router.post("/admin/users", status_code=201, summary="Create user (admin)")
async def admin_create_user(payload: admin_mod.UserCreate):
    from app.api.v1.admin import create_user as _create
    return await _create(payload)


@api_router.get("/admin/users", summary="List users (admin)")
async def admin_list_users():
    from app.api.v1.admin import list_users as _list
    return await _list()


@api_router.get("/admin/users/{user_id}", summary="Get user (admin)")
async def admin_get_user(user_id):
    from app.api.v1.admin import get_user as _get
    return await _get(user_id)


@api_router.patch("/admin/users/{user_id}", summary="Update user (admin)")
async def admin_update_user(user_id):
    from app.api.v1.admin import update_user as _update
    return {"detail": "update endpoint"}


@api_router.post("/admin/plans", status_code=201, summary="Create plan (admin)")
async def admin_create_plan(payload: admin_mod.PlanBase):
    from app.api.v1.admin import create_plan as _create
    return await _create(payload)


@api_router.get("/admin/plans", summary="List plans (admin)")
async def admin_list_plans():
    from app.api.v1.admin import list_plans as _list
    return await _list()


@api_router.post("/admin/refunds", status_code=201, summary="Create refund (admin)")
async def admin_create_refund(payload: admin_mod.RefundBase):
    from app.api.v1.admin import create_refund as _create
    return await _create(payload)


@api_router.get("/admin/refunds", summary="List refunds (admin)")
async def admin_list_refunds():
    from app.api.v1.admin import list_refunds as _list
    return await _list()


@api_router.get("/admin/analytics", summary="Get analytics (admin)")
async def admin_analytics():
    from app.api.v1.admin import get_analytics as _get
    return await _get()

# ------------------------------
# Profiles endpoints (mounted under /profiles)
# ------------------------------
from app.api.v1 import profiles as profiles_mod

@api_router.post("/profiles", status_code=201, summary="Create profile")
async def create_profile(payload: profiles_mod.ProfileCreate):
    from app.api.v1.profiles import create_profile as _create
    return await _create(payload)


@api_router.get("/profiles", summary="List profiles")
async def list_profiles():
    from app.api.v1.profiles import list_profiles as _list
    return await _list()


@api_router.get("/profiles/{profile_id}", summary="Get profile")
async def get_profile(profile_id):
    from app.api.v1.profiles import _find_profile as _find
    return await _find(profile_id)


@api_router.patch("/profiles/{profile_id}", summary="Update profile")
async def update_profile(profile_id):
    from app.api.v1.profiles import update_profile as _update
    return {"detail": "profile update endpoint"}


@api_router.post("/profiles/{profile_id}/watch-progress", summary="Update watch progress")
async def update_watch_progress(profile_id, payload: dict):
    from app.api.v1.profiles import update_watch_progress as _update
    return await _update(profile_id, payload)


@api_router.post("/profiles/{profile_id}/toggle-favorite/{video_id}", summary="Toggle favorite")
async def toggle_favorite(profile_id, video_id: str):
    from app.api.v1.profiles import toggle_favorite as _toggle
    return await _toggle(profile_id, video_id)


@api_router.get("/profiles/{profile_id}/recommendations", summary="Get recommendations")
async def get_recommendations(profile_id):
    from app.api.v1.profiles import get_recommendations as _rec
    return await _rec(profile_id)

# ------------------------------
# Billing endpoints (mounted under /billing)
# ------------------------------
from app.api.v1 import billing as billing_mod

@api_router.post("/billing/plans", status_code=201, summary="Create plan (admin)")
async def billing_create_plan(payload: billing_mod.PlanBase):
    from app.api.v1.billing import create_plan as _create
    return await _create(payload)


@api_router.get("/billing/plans", summary="List plans (admin)")
async def billing_list_plans():
    from app.api.v1.billing import list_plans as _list
    return await _list()


@api_router.post("/billing/subscriptions", status_code=201, summary="Create subscription")
async def billing_create_subscription(payload: billing_mod.SubscriptionCreate):
    from app.api.v1.billing import create_subscription as _create
    return await _create(payload)


@api_router.get("/billing/subscriptions/{user_id}", summary="List user subscriptions")
async def billing_list_user_subscriptions(user_id):
    from app.api.v1.billing import list_user_subscriptions as _list
    return await _list(user_id)


@api_router.post("/billing/subscriptions/{subscription_id}/cancel", summary="Cancel subscription")
async def billing_cancel_subscription(subscription_id):
    from app.api.v1.billing import cancel_subscription as _cancel
    return await _cancel(subscription_id)


@api_router.post("/billing/subscriptions/{subscription_id}/resume", summary="Resume subscription")
async def billing_resume_subscription(subscription_id):
    from app.api.v1.billing import resume_subscription as _resume
    return await _resume(subscription_id)


@api_router.post("/billing/webhook", summary="Stripe/Razorpay webhook")
async def billing_webhook(payload):
    from app.api.v1.billing import webhook as _webhook
    return await _webhook(payload)


@api_router.post("/billing/entitlement/check", summary="Check entitlement before playback")
async def billing_check_entitlement(payload):
    from app.api.v1.billing import check_entitlement as _check
    return await _check(payload)


@api_router.post("/billing/coupons", status_code=201, summary="Create coupon (admin)")
async def billing_create_coupon(payload: billing_mod.CouponBase):
    from app.api.v1.billing import create_coupon as _create
    return await _create(payload)


@api_router.get("/billing/coupons", summary="List coupons")
async def billing_list_coupons():
    from app.api.v1.billing import list_coupons as _list
    return await _list()


@api_router.post("/billing/coupons/validate", summary="Validate coupon")
async def billing_validate_coupon(code: str = ...):
    from app.api.v1.billing import validate_coupon as _validate
    return await _validate(code)
