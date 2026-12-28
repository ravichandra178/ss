from fastapi import APIRouter, Depends, HTTPException, status, Header
from pydantic import BaseModel, Field
from typing import Optional

router = APIRouter(prefix="/brand", tags=["brand"])


# ------------------------------------------------------------------
# Simple in-memory brand store (single brand, admin‑only writes)
# ------------------------------------------------------------------

class BrandPatch(BaseModel):
    name: Optional[str] = None
    tagline: Optional[str] = None
    logo_url: Optional[str] = None
    favicon_url: Optional[str] = None
    primary_color: Optional[str] = None
    secondary_color: Optional[str] = None
    font_family: Optional[str] = None
    footer_text: Optional[str] = None
    support_email: Optional[str] = None
    social_links: Optional[dict] = None  # e.g. {"twitter": "..."}


# Default brand data – in production this would be the single DB row.
_default_brand = {
    "name": "My OTT",
    "tagline": "Stream anything",
    "logo_url": None,
    "favicon_url": None,
    "primary_color": "#141414",
    "secondary_color": "#e50914",
    "font_family": "Roboto, sans-serif",
    "footer_text": "© 2025 My OTT",
    "support_email": "support@myott.example",
    "social_links": {"twitter": "https://x.com/myott", "facebook": "https://facebook.com/myott"},
}


_current_brand = _default_brand.copy()


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------

def _require_admin(x_admin: str = Header(None)):
    """Admin check via X-Admin header. In production use proper auth."""
    if x_admin != "true":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )


# ------------------------------------------------------------------
# Endpoints
# ------------------------------------------------------------------

@router.get("", status_code=200, summary="Get brand settings (public)")
async def get_brand():
    """Return the current brand configuration. Used by the frontend,
    emails and PWA manifest."""
    return _current_brand


@router.patch("", status_code=200, summary="Update brand settings (admin)")
async def patch_brand(
    payload: BrandPatch,
    _admin: None = Depends(_require_admin),
):
    """Admin‑only: patch brand fields. Changes propagate to site,
    emails and PWA manifest without a rebuild."""
    global _current_brand
    updates = payload.dict(exclude_unset=True)
    if not updates:
        raise HTTPException(status_code=400, detail="No fields to update")
    for key, value in updates.items():
        if key in _current_brand:
            _current_brand[key] = value
        else:
            raise HTTPException(status_code=400, detail=f"Unknown field: {key}")
    return {"detail": "Brand updated", "brand": _current_brand}


@router.post("/reset", status_code=200, summary="Reset brand to defaults (admin)")
async def reset_brand(_admin: None = Depends(_require_admin)):
    global _current_brand
    _current_brand = _default_brand.copy()
    return {"detail": "Brand reset to defaults", "brand": _current_brand}
