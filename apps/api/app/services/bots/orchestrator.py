from __future__ import annotations

import asyncio
from time import perf_counter
from typing import Any

from app.schemas.common import ProductSummary
from app.schemas.search import SearchFilters, SearchRequest, SearchResponse
from app.services.bots.base import ShoppingBot
from app.services.bots.deduplication_bot import DeduplicationBot
from app.services.bots.marketplace_bot import MarketplaceBot
from app.services.bots.marketplace_planner_bot import MarketplacePlannerBot
from app.services.bots.normalizer_bot import ProductNormalizerBot
from app.services.bots.query_bot import QueryUnderstandingBot
from app.services.bots.recommendation_bot import RecommendationBot
from app.services.data_store import DISCLOSURES, store
from app.services.deal_scoring import deal_scoring_agent


BOT_NAME_MAP = {
    "AmazonBot": "amazon",
    "FlipkartBot": "flipkart",
    "MyntraBot": "myntra",
    "AjioBot": "ajio",
    "CromaBot": "croma",
    "RelianceDigitalBot": "reliance_digital",
    "NykaaBot": "nykaa",
    "JioMartBot": "jiomart",
    "BigBasketBot": "bigbasket",
    "BlinkitBot": "blinkit",
    "ZeptoBot": "zepto",
    "SwiggyInstamartBot": "swiggy_instamart",
}


class MainShoppingBrainBot(ShoppingBot):
    name = "MainShoppingBrainBot"
    bot_type = "deterministic"

    def _apply_filters(self, products: list[ProductSummary], filters: SearchFilters) -> list[ProductSummary]:
        filtered = products
        if filters.categories:
            filtered = [product for product in filtered if product.category in filters.categories]
        if filters.brands:
            filtered = [product for product in filtered if product.brand in filters.brands]
        if filters.marketplaces:
            filtered = [
                product for product in filtered if any(offer.marketplace in filters.marketplaces for offer in product.offers)
            ]
        if filters.price_max is not None:
            filtered = [product for product in filtered if min(offer.price for offer in product.offers) <= filters.price_max]
        if filters.price_min is not None:
            filtered = [product for product in filtered if min(offer.price for offer in product.offers) >= filters.price_min]
        if filters.rating_min is not None:
            filtered = [product for product in filtered if product.best_offer.rating >= filters.rating_min]
        if filters.availability:
            filtered = [product for product in filtered if product.best_offer.availability == filters.availability]
        if filters.discount_min is not None:
            filtered = [product for product in filtered if product.best_offer.discount_percentage >= filters.discount_min]
        if filters.return_policy:
            filtered = [product for product in filtered if filters.return_policy.lower() in product.best_offer.return_policy.lower()]
        if filters.delivery_speed:
            filtered = [product for product in filtered if filters.delivery_speed.lower() in product.best_offer.delivery_time.lower()]
        return filtered

    async def execute(self, input_data: dict[str, Any]) -> dict[str, Any]:
        payload = SearchRequest.model_validate(input_data["payload"])
        partial_failures: list[str] = []

        query_bot = QueryUnderstandingBot(self.trace_id)
        intent = await query_bot.run({"query": payload.query, "category": payload.category, "pincode": payload.pincode})

        planner_bot = MarketplacePlannerBot(self.trace_id)
        plan = await planner_bot.run(intent)

        async def call_marketplace(bot_name: str) -> dict[str, Any]:
            marketplace = BOT_NAME_MAP[bot_name]
            market_bot = MarketplaceBot(self.trace_id, marketplace, bot_name)
            result = await market_bot.run({"query": payload.query, "filters": payload.filters.model_dump(), "pincode": payload.pincode})
            if marketplace in {"blinkit", "zepto"} and not payload.pincode:
                partial_failures.append(marketplace)
            if result["raw_result_count"] == 0 and marketplace in {"blinkit", "zepto"} and not payload.pincode:
                partial_failures.append(f"{marketplace}:pincode_required")
            return result

        raw_batches = await asyncio.gather(*(call_marketplace(bot_name) for bot_name in plan["selected_bots"]))
        raw_results = [record for batch in raw_batches for record in batch["results"]]

        normalizer = ProductNormalizerBot(self.trace_id)
        normalized = await normalizer.run({"raw_results": raw_results})

        deduper = DeduplicationBot(self.trace_id)
        deduped = await deduper.run({"products": normalized["products"]})

        filtered = self._apply_filters([ProductSummary.model_validate(item) for item in deduped["products"]], payload.filters)
        ranked = deal_scoring_agent.rank_products(filtered, payload.sort)
        self.record_state(
            step_name="rank_products",
            input_json={"sort": payload.sort, "product_count": len(filtered)},
            output_json={"ranked_ids": [product.id for product in ranked]},
            decision_json={"sort": payload.sort},
            confidence=0.95,
            status="success",
        )

        recommender = RecommendationBot(self.trace_id)
        recommendation = await recommender.run({"ranked_products": [product.model_dump() for product in ranked], "intent": intent["intent"]})

        store.record_search_history(
            {
                "query": payload.query,
                "normalized_query": intent,
                "image_url": None,
                "pincode": payload.pincode,
                "result_count": len(ranked),
                "trace_id": self.trace_id,
                "created_at": store.get_trace(self.trace_id).started_at.isoformat(),
            }
        )
        return {
            "query_id": self.trace_id,
            "normalized_query": intent,
            "products": [product.model_dump() for product in ranked],
            "facets": {
                "marketplaces": sorted({offer.marketplace for product in ranked for offer in product.offers}),
                "brands": sorted({product.brand for product in ranked}),
                "categories": sorted({product.category for product in ranked}),
            },
            "agent_trace_id": self.trace_id,
            "partial_failures": partial_failures,
            "recommendation": recommendation,
            "disclosures": DISCLOSURES,
        }

    def fallback(self, input_data: dict[str, Any], error: Exception) -> Any:
        return {
            "query_id": self.trace_id,
            "normalized_query": {"intent": "product_search", "raw_query": input_data["payload"]["query"], "location_required": False},
            "products": [],
            "facets": {"marketplaces": [], "brands": [], "categories": []},
            "agent_trace_id": self.trace_id,
            "partial_failures": [str(error)],
            "recommendation": {"highlights": [], "reasoning": "Fallback response returned after orchestration error."},
            "disclosures": DISCLOSURES,
        }
