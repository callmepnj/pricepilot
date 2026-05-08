from fastapi import APIRouter, HTTPException

from app.core.auth import create_admin_token
from app.core.config import get_settings
from app.schemas.search import AuthLoginRequest

router = APIRouter()
settings = get_settings()


@router.post("/auth/admin/login")
async def admin_login(payload: AuthLoginRequest) -> dict:
    if payload.email != settings.admin_email or payload.password != settings.admin_password:
        raise HTTPException(status_code=401, detail="Invalid admin credentials")
    return {"access_token": create_admin_token(payload.email), "token_type": "bearer"}
