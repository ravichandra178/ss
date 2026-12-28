"""
Security middleware for the OTT platform.
Implements OWASP Top 10 security headers.
"""

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware


class SecurityMiddleware(BaseHTTPMiddleware):
    """Middleware that adds security headers to every response."""
    
    async def dispatch(self, request: Request, call_next):
        # Call the next middleware/route
        response = await call_next(request)
        
        # Core security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "script-src 'self'; "
            "style-src 'self'; "
            "img-src 'self'; "
            "connect-src 'self'; "
            "font-src 'self'; "
            "frame-ancestors 'DENY'"
        )
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        
        # CORS - only for allowed origins
        origin = request.headers.get("origin", "")
        allowed_origins = ["http://localhost:3000", "http://localhost:8000"]
        if origin in allowed_origins:
            response.headers["Access-Control-Allow-Origin"] = origin
            response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
            response.headers["Access-Control-Allow-Headers"] = (
                "Content-Type, Authorization, X-Admin-Token"
            )
        
        return response