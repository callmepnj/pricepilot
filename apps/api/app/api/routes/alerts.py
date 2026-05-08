from fastapi import APIRouter, HTTPException

from app.schemas.search import AlertCreateRequest
from app.services.data_store import store

router = APIRouter()


@router.post("/alerts")
async def create_alert(payload: AlertCreateRequest) -> dict:
    if not store.get_product(payload.product_id):
        raise HTTPException(status_code=404, detail="Product not found")
    return store.save_alert(payload.model_dump())


@router.get("/alerts")
async def list_alerts() -> list[dict]:
    return store.alerts


@router.delete("/alerts/{alert_id}")
async def delete_alert(alert_id: str) -> dict:
    store.remove_alert(alert_id)
    return {"status": "deleted", "id": alert_id}
