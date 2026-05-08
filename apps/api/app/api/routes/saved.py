from fastapi import APIRouter, HTTPException

from app.schemas.search import SavedCreateRequest
from app.services.data_store import store

router = APIRouter()


@router.post("/saved")
async def save_product(payload: SavedCreateRequest) -> dict:
    if not store.get_product(payload.product_id):
        raise HTTPException(status_code=404, detail="Product not found")
    item = store.save_product(payload.product_id, payload.user_id)
    return item.model_dump()


@router.get("/saved")
async def list_saved() -> dict:
    return {"items": [item.model_dump() for item in store.list_saved_products()]}


@router.delete("/saved/{saved_id}")
async def delete_saved(saved_id: str) -> dict:
    store.remove_saved_product(saved_id)
    return {"status": "deleted", "id": saved_id}
