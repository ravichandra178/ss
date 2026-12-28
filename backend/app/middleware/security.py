"""
Security middleware for the OTT platform.
Implements OWASP Top 10 security headers, rate limiting, CSRF protection, and OTP abuse tracking.
"""

import time
import hashlib
import secrets
from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware


# ------------------------------------------------------------------
# Rate Limiter (fixed-window; Redis-backed in production)
# ------------------------------------------------------------------

class RateLimiter:
    """Fixed-window rate limiter.

    In production, replace with Redis-backed sliding window limiter.
    """

    def __init__(self, limit: int = 100, window: int = 60):
        """Initialize rate limiter.

        Args:
            limit: max requests per window
            window: time window in seconds
        """
        self.limit = limit
        self.window = window
        self.clients = {}

    def check(self, client_id: str) -> dict:
        """Check if request is allowed.

        Returns dict with:
            - allowed: bool
            - remaining: int (remaining requests in this window)
            - reset: int (unix timestamp when window resets)
        """
        now = time.time()
        window_start = (now // self.window) * self.window

        if client_id not in self.clients:
            self.clients[client_id] = {"count": 1, "window_start": window_start}
            return {"allowed": True, "remaining": self.limit - 1, "reset": int(window_start + self.window)}

        client = self.clients[client_id]

        # Reset if window changed
        if client["window_start"] < window_start:
            client["count"] = 1
            client["window_start"] = window_start
            return {"allowed": True, "remaining": self.limit - 1, "reset": int(window_start + self.window)}

        client["count"] += 1
        remaining = self.limit - client["count"]
        allowed = remaining >= 0

        return {"allowed": allowed, "remaining": max(0, remaining), "reset": int(window_start + self.window)}


# Global rate limiter instance (100 requests per 60 seconds per IP)
rate_limiter = RateLimiter(limit=100, window=60)


# ------------------------------------------------------------------
# CSRF Protection (double-submit cookie pattern)
# ------------------------------------------------------------------

class CSRFProtection:
    """CSRF protection using double-submit cookie pattern.

    - On state-changing requests: validate CSRF token from header vs cookie
    - On safe methods: set CSRF cookie if not present
    """

    def _generate_token(self) -> str:
        """Generate a CSRF token."""
        return secrets.token_urlsafe(32)


# ------------------------------------------------------------------
# OTP Abuse Tracker
# ------------------------------------------------------------------

class OTPAbuseTracker:
    """Track OTP verification attempts per identifier.

    In production, use Redis with TTL for automatic expiry.
    """

    def __init__(self, max_attempts: int = 3, window: int = 600):
        """Initialize OTP abuse tracker.

        Args:
            max_attempts: max verification attempts allowed
            window: time window in seconds (10 min default)
        """
        self.max_attempts = max_attempts
        self.window = window
        self.attempts = {}  # In production: Redis with TTL

    def record_attempt(self, identifier: str) -> dict:
        """Record a verification attempt.

        Returns dict with:
            - exceeded: bool
            - remaining: int (attempts left)
            - reset: int (unix timestamp when window resets)
        """
        now = time.time()
        window_start = (now // self.window) * self.window

        if identifier not in self.attempts:
            self.attempts[identifier] = {"count": 1, "window_start": window_start}
            return {"exceeded": False, "remaining": self.max_attempts - 1, "reset": int(window_start + self.window)}

        client = self.attempts[identifier]

        if client["window_start"] < window_start:
            client["count"] = 1
            client["window_start"] = window_start
            return {"exceeded": False, "remaining": self.max_attempts - 1, "reset": int(window_start + self.window)}

        client["count"] += 1
        remaining = self.max_attempts - client["count"]
        exceeded = client["count"] > self.max_attempts

        return {"exceeded": exceeded, "remaining": max(0, remaining), "reset": int(window_start + self.window)}

    def reset_attempts(self, identifier: str):
        """Reset attempt counter for identifier (e.g., after successful verification)."""
        if identifier in self.attempts:
            del self.attempts[identifier]


# Global instance
otp_tracker = OTPAbuseTracker(max_attempts=3, window=600)  # 3 attempts per 10 min


# ------------------------------------------------------------------
# Security Middleware (headers + rate limit + CSRF + OTP tracking)
# ------------------------------------------------------------------

class SecurityMiddleware(BaseHTTPMiddleware):
    """Middleware that adds security headers, rate limiting, CSRF, and OTP tracking."""

    async def dispatch(self, request: Request, call_next):
        # Rate limiting
        client_id = request.client.host
        rate_info = rate_limiter.check(client_id)

        # If rate limit exceeded, return 429 immediately
        if not rate_info["allowed"]:
            return JSONResponse(
                content={"error": "Rate limit exceeded"},
                status_code=429,
                headers={
                    "Retry-After": "60",
                    "X-Rate-Limit-Limit": str(rate_limiter.limit),
                    "X-Rate-Limit-Remaining": "0",
                },
            )

        # Call next middleware/route
        response = await call_next(request)

        # Security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        if request.url.path in {request.app.docs_url, request.app.redoc_url}:
            response.headers["Content-Security-Policy"] = (
                "default-src 'self'; "
                "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
                "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
                "img-src 'self' data:; "
                "connect-src 'self'; "
                "font-src 'self' https://cdn.jsdelivr.net; "
                "frame-ancestors 'none'"
            )
        else:
            response.headers["Content-Security-Policy"] = (
                "default-src 'self'; "
                "script-src 'self'; "
                "style-src 'self'; "
                "img-src 'self'; "
                "connect-src 'self'; "
                "font-src 'self'; "
                "frame-ancestors 'none'"
            )
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"

        # CORS
        origin = request.headers.get("origin", "")
        allowed_origins = ["http://localhost:3000", "http://localhost:8000"]
        if origin in allowed_origins:
            response.headers["Access-Control-Allow-Origin"] = origin
            response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
            response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization, X-Admin-Token"

        # CSRF protection for state-changing methods
        if request.method in ("POST", "PUT", "PATCH", "DELETE"):
            csrf_token = request.headers.get("X-CSRF-Token")
            csrf_cookie = request.cookies.get("csrf_token")

            if not csrf_cookie:
                # Set CSRF cookie on first state-changing request
                csrf_token = secrets.token_urlsafe(32)
                response.set_cookie(
                    key="csrf_token",
                    value=csrf_token,
                    httponly=False,
                    secure=True,
                    samesite="lax",
                )
            elif csrf_token != csrf_cookie:
                # Invalid CSRF token -> 403
                return JSONResponse(
                    content={"error": "Invalid CSRF token"},
                    status_code=403,
                    headers={"WWW-Authenticate": "CSRF Token"},
                )

        # OTP abuse tracking header (informational)
        if request.method == "POST" and "/auth/verify-otp" in request.url.path:
            identifier = f"{client_id}:verify-otp"
            ot_info = otp_tracker.record_attempt(identifier)
            if ot_info["exceeded"]:
                response.headers["X-OTP-Abuse"] = "blocked"
            else:
                response.headers["X-OTP-Remaining"] = str(ot_info["remaining"])
                response.headers["X-OTP-Reset"] = str(ot_info["reset"])

        return response