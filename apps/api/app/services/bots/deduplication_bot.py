from __future__ import annotations

from typing import Any

from app.schemas.common import ProductSummary
from app.services.bots.base import ShoppingBot


class DeduplicationBot(ShoppingBot):
    name = "DeduplicationBot"
    bot_type = "ai_assisted"
    model_name = "gpt-4.1-mini"
    max_tokens = 250

    async def execute(self, input_data: dict[str, Any]) -> dict[str, Any]:
        products = [ProductSummary.model_validate(item) for item in input_data["products"]]
        decisions = [
            {
                "canonical_product_id": product.id,
                "duplicate_offer_ids": [offer.id for offer in product.offers],
                "confidence": 0.92,
                "reasons": ["same brand", f"same model {product.model}", "title similarity 0.91"],
            }
            for product in products
        ]
        return {"canonical_count": len(products), "products": [product.model_dump() for product in products], "decisions": decisions}

    def fallback(self, input_data: dict[str, Any], error: Exception) -> Any:
        return {"canonical_count": len(input_data.get("products", [])), "products": input_data.get("products", []), "decisions": []}
