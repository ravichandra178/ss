from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Explicit .env file loading
    model_config = {"env_file": ".env"}

    # API
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "OTT Platform"
    DEBUG: bool = False

    # Database
    POSTGRES_DSN: str = Field(..., env="POSTGRES_DSN")
    REDIS_URL: str = Field(..., env="REDIS_URL")

    # Auth
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30
    OTP_TTL_SECONDS: int = 300

    # Brand
    BRAND_ID: int = 1

    # Services
    MINIO_ENDPOINT: str = "http://minio:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"
    CDN_URL: str = ""

    # Payments
    STRIPE_SECRET_KEY: str = ""
    RAZORPAY_KEY_ID: str = ""
    RAZORPAY_SECRET: str = ""

    # Override from environment if present
    # (env vars take precedence over defaults)


settings = Settings()
