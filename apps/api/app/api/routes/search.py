from fastapi import APIRouter

from app.schemas.search import SearchRequest, SearchResponse
from app.services.search_engine import search_engine

router = APIRouter()


@router.post("/search", response_model=SearchResponse)
async def search(payload: SearchRequest) -> SearchResponse:
    return await search_engine.search(payload)
