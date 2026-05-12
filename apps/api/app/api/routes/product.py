from fastapi import APIRouter, HTTPException

from app.schemas.common import ProductSummary
from app.services.data_store import store
from app.services.price_intelligence.service import price_intelligence_service

router = APIRouter()


@router.get("/product/{product_id}", response_model=ProductSummary)
async def get_product(product_id: str) -> ProductSummary:
    product = store.get_product(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.get("/price-history/{product_id}")
async def price_history(product_id: str) -> dict:
    product = store.get_product(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    grouped_history = store.price_history_for_group(product_id)
    summary = price_intelligence_service.summarize(product)
    return {
        "product_id": product_id,
        "price_history": [point.model_dump() for point in product.price_history],
        **summary,
        **(grouped_history or {}),
    }
