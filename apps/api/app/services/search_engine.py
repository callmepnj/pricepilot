from __future__ import annotations

from app.schemas.search import SearchRequest, SearchResponse
from app.services.bots.orchestrator import MainShoppingBrainBot
from app.services.data_store import store


class SearchEngine:
    async def search(self, payload: SearchRequest) -> SearchResponse:
        trace = store.create_trace(query=payload.query, query_type="text", pincode=payload.pincode)
        bot = MainShoppingBrainBot(trace.id)
        try:
            result = await bot.run({"payload": payload.model_dump()})
            response = SearchResponse.model_validate(result)
            store.complete_trace(trace.id, len(response.products))
            return response
        except Exception as error:
            store.complete_trace(trace.id, 0, error_message=str(error))
            raise

    async def search_with_existing_trace(self, payload: SearchRequest, trace_id: str) -> SearchResponse:
        bot = MainShoppingBrainBot(trace_id)
        try:
            result = await bot.run({"payload": payload.model_dump()})
            response = SearchResponse.model_validate(result)
            store.complete_trace(trace_id, len(response.products))
            return response
        except Exception as error:
            store.complete_trace(trace_id, 0, error_message=str(error))
            raise


search_engine = SearchEngine()
