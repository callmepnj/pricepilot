from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import admin, affiliate, agent_state, alerts, auth, compare, compliance, image_search, product, saved, search
from app.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title="DealLens AI API",
    description="AI-powered shopping search engine MVP with compliant mock connectors.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def secure_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "same-origin"
    return response


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "app": "DealLens AI API"}


app.include_router(search.router, prefix="/api", tags=["search"])
app.include_router(image_search.router, prefix="/api", tags=["image-search"])
app.include_router(product.router, prefix="/api", tags=["product"])
app.include_router(compare.router, prefix="/api", tags=["compare"])
app.include_router(alerts.router, prefix="/api", tags=["alerts"])
app.include_router(saved.router, prefix="/api", tags=["saved"])
app.include_router(auth.router, prefix="/api", tags=["auth"])
app.include_router(affiliate.router, prefix="/api", tags=["affiliate"])
app.include_router(compliance.router, prefix="/api", tags=["compliance"])
app.include_router(admin.router, prefix="/api", tags=["admin"])
app.include_router(agent_state.router, prefix="/api", tags=["agent-state"])
