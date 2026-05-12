from __future__ import annotations

from typing import Any

from app.schemas.common import MarketplaceOffer, ProductSummary
from app.services.bots.base import ShoppingBot
from app.services.data_store import store
from app.services.search_quality import product_accuracy_validator


class ProductNormalizerBot(ShoppingBot):
    name = "ProductNormalizerBot"
    bot_type = "ai_assisted"
    model_name = "gpt-4.1-mini"
    max_tokens = 250

    async def execute(self, input_data: dict[str, Any]) -> dict[str, Any]:
        normalized: list[ProductSummary] = []
        grouped: dict[str, dict[str, Any]] = {}
        for record in input_data["raw_results"]:
            product_id = record["product_id"]
            if product_id not in grouped:
                base_product = record.get("product")
                product = ProductSummary.model_validate(base_product) if base_product else store.get_product(product_id)
                if not product:
                    continue
                grouped[product_id] = {"product": product.model_copy(deep=True), "offers": []}
            offer_payload = record.get("offer")
            if not offer_payload:
                continue
            grouped[product_id]["offers"].append(MarketplaceOffer.model_validate(offer_payload))
        for item in grouped.values():
            product = item["product"]
            offers = item["offers"]
            if not offers:
                continue
            product.offers = offers
            product.offers = [product_accuracy_validator.enrich_offer(offer) for offer in offers]
            product.best_offer = min(product.offers, key=lambda offer: offer.price)
            normalized.append(product)
        return {"normalized_count": len(normalized), "products": [item.model_dump() for item in normalized]}

    def fallback(self, input_data: dict[str, Any], error: Exception) -> Any:
        return {"normalized_count": 0, "products": []}
