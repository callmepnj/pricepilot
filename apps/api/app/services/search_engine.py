from __future__ import annotations

from app.schemas.search import SearchRequest, SearchResponse
from app.services.bots.orchestrator import MainShoppingBrainBot
from app.services.data_store import store


class SearchEngine:
    async def search(self, payload: SearchRequest) -> SearchResponse:
        trace = store.create_trace(query=payload.query, query_type="text", pincode=payload.pincode)
        bot = MainShoppingBrainBot(trace.id)
        result = await bot.run({"payload": payload.model_dump()})
        store.complete_trace(trace.id, len(result["products"]))
        return SearchResponse.model_validate(result)

    async def search_with_existing_trace(self, payload: SearchRequest, trace_id: str) -> SearchResponse:
        bot = MainShoppingBrainBot(trace_id)
        result = await bot.run({"payload": payload.model_dump()})
        store.complete_trace(trace_id, len(result["products"]))
        return SearchResponse.model_validate(result)


search_engine = SearchEngine()
