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
    affiliate_links_enabled: bool = True
    amazon_associate_tag: str = "pricepilot05f-21"
    amazon_associate_country: str = "IN"
    amazon_marketplace_domain: str = "amazon.in"
    earnkaro_mode: str = "manual"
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
        affiliate_links_enabled=os.getenv("AFFILIATE_LINKS_ENABLED", "true").lower() == "true",
        amazon_associate_tag=os.getenv("AMAZON_ASSOCIATE_TAG", os.getenv("AMAZON_AFFILIATE_TAG", "pricepilot05f-21")),
        amazon_associate_country=os.getenv("AMAZON_ASSOCIATE_COUNTRY", "IN"),
        amazon_marketplace_domain=os.getenv("AMAZON_MARKETPLACE_DOMAIN", "amazon.in"),
        earnkaro_mode=os.getenv("EARNKARO_MODE", "manual"),
        admin_email=os.getenv("ADMIN_EMAIL", "admin@deallens.ai"),
        admin_password=os.getenv("ADMIN_PASSWORD", "DealLensAdmin123!"),
        demo_mode=os.getenv("DEMO_MODE", "true").lower() == "true",
    )
