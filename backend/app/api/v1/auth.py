from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field, EmailStr
from typing import Optional

router = APIRouter(prefix="/auth", tags=["auth"])

# In-memory OTP store for development; in production this would be Redis
_otp_store: dict = {}


class SendOTPRequest(BaseModel):
    contact: EmailStr  # can be email or phone; simplified to EmailStr
    channel: Optional[str] = "email"  # email or sms


class VerifyOTPRequest(BaseModel):
    contact: EmailStr
    code: str


# ---------- Dev OTP adapter ----------
def send_otp_dev(contact: str, channel: str) -> str:
    """Generate a 6-digit OTP and store it. Returns the code."""
    import random, re
    code = f"{random.randint(100000, 999999)}"
    _otp_store[contact.lower()] = code
    # In a real app we would email/SMS the code; here we just store it.
    print(f"[DEV] OTP for {contact} ({channel}): {code}")
    return code


def verify_otp_dev(contact: str, code: str) -> bool:
    """Check stored OTP against provided code. Returns True if match."""
    stored = _otp_store.get(contact.lower())
    if stored == code:
        # Optionally delete used OTP
        del _otp_store[contact.lower()]
        return True
    return False


# ---------- Endpoints ----------

@router.post("/send-otp", status_code=202)
async def send_otp(req: SendOTPRequest):
    """Send OTP via email/SMS (dev adapter)."""
    code = send_otp_dev(req.contact, req.channel)
    return {"detail": "OTP sent", "contact": req.contact}


@router.post("/verify-otp", status_code=200)
async def verify_otp(req: VerifyOTPRequest):
    """Verify OTP code."""
    if verify_otp_dev(req.contact, req.code):
        # In real app we would issue access/refresh tokens here
        return {"detail": "OTP verified", "contact": req.contact}
    raise HTTPException(status_code=400, detail="Invalid OTP")


# ---------- Google OAuth placeholders ----------

class GoogleLoginRequest(BaseModel):
    # No fields needed; just initiates OAuth flow
    pass


@router.get("/google", include_in_schema=False)
async def google_login():
    """Initiate Google OAuth flow."""
    # In production: redirect to Google OAuth consent screen.
    # Dev: return a placeholder URL.
    return {
        "detail": "Redirect to Google OAuth",
        "auth_url": "https://accounts.google.com/oauth/authorize?client_id=YOUR_CLIENT_ID&redirect_uri=YOUR_REDIRECT&response_type=code&scope=openid%20profile%20email"
    }


@router.get("/google/callback", include_in_schema=False)
async def google_callback(code: str = ""):
    """Handle Google OAuth callback."""
    # In production: exchange code for tokens, create/update user.
    # Dev: return placeholder success.
    return {"detail": "Google auth callback received", "code": code}


# ---------- Endpoints for production adapters ----------
# These will be replaced by real service integrations later.
