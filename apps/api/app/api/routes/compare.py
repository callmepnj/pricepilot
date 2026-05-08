from fastapi import APIRouter

from app.schemas.search import CompareRequest, CompareResponse
from app.services.data_store import store

router = APIRouter()


@router.post("/compare", response_model=CompareResponse)
async def compare(payload: CompareRequest) -> CompareResponse:
    products = [product for product_id in payload.product_ids if (product := store.get_product(product_id))]
    return CompareResponse(products=products)
