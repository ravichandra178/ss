from fastapi import FastAPI
from .api.v1.router import api_router
from .api.v1 import billing as billing_mod
from .config import settings
from .middleware.security import SecurityMiddleware, otp_tracker

app = FastAPI(
    title=settings.PROJECT_NAME,
    version="0.1.0",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url=f"{settings.API_V1_STR}/docs",
    redoc_url=f"{settings.API_V1_STR}/redoc",
)

# Add security middleware
app.add_middleware(SecurityMiddleware)

# Include versioned API router
app.include_router(api_router, prefix=settings.API_V1_STR)

# Include billing routes
app.include_router(billing_mod.router, prefix=f"{settings.API_V1_STR}/billing", tags=["billing"])

@app.get("/health", include_in_schema=False)
async def health():
    return {"status": "ok"}