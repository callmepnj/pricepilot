from functools import lru_cache
import os

from pydantic import BaseModel, Field


class Settings(BaseModel):
    app_env: str = "development"
    storage_mode: str = "in_memory"
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])
    redis_url: str = "redis://localhost:6379/0"
    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/deallens"
    opensearch_url: str = "http://localhost:9200"
    max_image_size_mb: int = 5
    mock_user_id: str = "demo-user"
    jwt_secret: str = "deallens-dev-secret"
    next_public_site_url: str = "http://localhost:3000"
    affiliate_mode: str = "disabled"
    admin_email: str = "admin@deallens.ai"
    admin_password: str = "DealLensAdmin123!"
    demo_mode: bool = True


@lru_cache
def get_settings() -> Settings:
    cors = os.getenv("CORS_ORIGINS", "http://localhost:3000")
    return Settings(
        app_env=os.getenv("APP_ENV", "development"),
        storage_mode=os.getenv("STORAGE_MODE", "in_memory"),
        cors_origins=[item.strip() for item in cors.split(",") if item.strip()],
        redis_url=os.getenv("REDIS_URL", "redis://localhost:6379/0"),
        database_url=os.getenv("DATABASE_URL", "postgresql+psycopg://postgres:postgres@localhost:5432/deallens"),
        opensearch_url=os.getenv("OPENSEARCH_URL", "http://localhost:9200"),
        max_image_size_mb=int(os.getenv("MAX_IMAGE_SIZE_MB", "5")),
        mock_user_id=os.getenv("MOCK_USER_ID", "demo-user"),
        jwt_secret=os.getenv("JWT_SECRET", "deallens-dev-secret"),
        next_public_site_url=os.getenv("NEXT_PUBLIC_SITE_URL", "http://localhost:3000"),
        affiliate_mode=os.getenv("AFFILIATE_MODE", "disabled"),
        admin_email=os.getenv("ADMIN_EMAIL", "admin@deallens.ai"),
        admin_password=os.getenv("ADMIN_PASSWORD", "DealLensAdmin123!"),
        demo_mode=os.getenv("DEMO_MODE", "true").lower() == "true",
    )
