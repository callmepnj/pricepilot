from __future__ import annotations

import asyncio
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
from app.services.search_quality import product_accuracy_validator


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

    def _filter_offers(self, offers: list, filters: SearchFilters) -> list:
        filtered = list(offers)
        if filters.marketplaces:
            filtered = [offer for offer in filtered if offer.marketplace in filters.marketplaces]
        if filters.price_max is not None:
            filtered = [offer for offer in filtered if offer.price <= filters.price_max]
        if filters.price_min is not None:
            filtered = [offer for offer in filtered if offer.price >= filters.price_min]
        if filters.rating_min is not None:
            filtered = [offer for offer in filtered if offer.rating >= filters.rating_min]
        if filters.availability:
            filtered = [offer for offer in filtered if offer.availability == filters.availability]
        if filters.discount_min is not None:
            filtered = [offer for offer in filtered if offer.discount_percentage >= filters.discount_min]
        if filters.return_policy:
            filtered = [offer for offer in filtered if filters.return_policy.lower() in offer.return_policy.lower()]
        if filters.delivery_speed:
            filtered = [offer for offer in filtered if filters.delivery_speed.lower() in offer.delivery_time.lower()]
        return filtered

    def _apply_filters(self, products: list[ProductSummary], filters: SearchFilters) -> list[ProductSummary]:
        filtered: list[ProductSummary] = []
        for product in products:
            if filters.categories and product.category not in filters.categories:
                continue
            if filters.brands and product.brand not in filters.brands:
                continue
            offers = self._filter_offers(product.offers, filters)
            if not offers:
                continue
            scoped_product = product.model_copy(deep=True)
            scoped_product.offers = offers
            scoped_product.best_offer = min(offers, key=lambda offer: offer.price)
            filtered.append(scoped_product)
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
            try:
                result = await asyncio.wait_for(
                    market_bot.run({"query": payload.query, "filters": payload.filters.model_dump(), "pincode": payload.pincode}),
                    timeout=market_bot.timeout_ms / 1000,
                )
            except asyncio.TimeoutError:
                market_bot.record_state(
                    step_name="run",
                    input_json={"query": payload.query, "filters": payload.filters.model_dump(), "pincode": payload.pincode},
                    output_json={"results": []},
                    decision_json={"fallback_strategy": "timeout"},
                    confidence=0.0,
                    status="fallback",
                    error_message=f"{marketplace} timed out",
                )
                result = {
                    "marketplace": marketplace,
                    "mode": store.connector_configs[marketplace]["mode"],
                    "raw_result_count": 0,
                    "results": [],
                    "partial_failure": f"{marketplace}:timeout",
                    "error_message": f"{marketplace} timed out",
                }
            partial_failure = result.get("partial_failure")
            if partial_failure and partial_failure not in partial_failures:
                partial_failures.append(partial_failure)
            return result

        raw_batches = await asyncio.gather(*(call_marketplace(bot_name) for bot_name in plan["selected_bots"]))
        raw_results = [record for batch in raw_batches for record in batch["results"]]

        normalizer = ProductNormalizerBot(self.trace_id)
        normalized = await normalizer.run({"raw_results": raw_results})

        deduper = DeduplicationBot(self.trace_id)
        deduped = await deduper.run({"products": normalized["products"]})

        quality_checked, quality_decisions = product_accuracy_validator.apply(
            [ProductSummary.model_validate(item) for item in deduped["products"]],
            payload.query,
            intent,
        )
        self.record_state(
            step_name="validate_product_accuracy",
            input_json={"query": payload.query, "candidate_count": len(deduped["products"])},
            output_json={"accepted_count": len(quality_checked), "decisions": quality_decisions},
            decision_json={"minimum_score": product_accuracy_validator.minimum_score},
            confidence=0.92,
            status="success",
        )

        filtered = self._apply_filters(quality_checked, payload.filters)
        ranked = deal_scoring_agent.rank_products(filtered, payload.sort)
        self.record_state(
            step_name="rank_products",
            input_json={"sort": payload.sort, "product_count": len(filtered)},
            output_json={
                "ranked_ids": [product.id for product in ranked],
                "ranking_reasons": [
                    {
                        "product_id": product.id,
                        "sort_position": index + 1,
                        "accuracy_score": product.accuracy_score,
                        "similarity_score": product.similarity_score,
                        "best_offer": product.best_offer.marketplace if product.offers else None,
                        "price_label": product.best_offer.price_label if product.offers else None,
                        "reason_shown": product.ranking_reason,
                    }
                    for index, product in enumerate(ranked)
                ],
            },
            decision_json={"sort": payload.sort, "price_sort_rule": "numeric price, missing last, verified preference, accuracy/similarity tie-breaks"},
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
