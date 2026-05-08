from __future__ import annotations

import base64
import hashlib
import hmac
import json
from datetime import UTC, datetime, timedelta

from fastapi import Header, HTTPException

from app.core.config import get_settings


def _sign(payload: str) -> str:
    secret = get_settings().jwt_secret.encode("utf-8")
    return hmac.new(secret, payload.encode("utf-8"), hashlib.sha256).hexdigest()


def create_admin_token(email: str) -> str:
    body = json.dumps(
        {
            "sub": email,
            "role": "admin",
            "exp": (datetime.now(UTC) + timedelta(hours=8)).isoformat(),
        },
        separators=(",", ":"),
    )
    encoded = base64.urlsafe_b64encode(body.encode("utf-8")).decode("utf-8")
    return f"{encoded}.{_sign(encoded)}"


def verify_admin_token(token: str) -> dict:
    try:
        encoded, signature = token.split(".", 1)
    except ValueError as exc:  # pragma: no cover - defensive
        raise HTTPException(status_code=401, detail="Invalid token format") from exc
    if not hmac.compare_digest(signature, _sign(encoded)):
        raise HTTPException(status_code=401, detail="Invalid token signature")
    payload = json.loads(base64.urlsafe_b64decode(encoded.encode("utf-8")).decode("utf-8"))
    exp = datetime.fromisoformat(payload["exp"])
    if exp < datetime.now(UTC):
        raise HTTPException(status_code=401, detail="Token expired")
    return payload


def require_admin(authorization: str | None = Header(default=None)) -> dict:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Admin auth required")
    token = authorization.split(" ", 1)[1]
    return verify_admin_token(token)
