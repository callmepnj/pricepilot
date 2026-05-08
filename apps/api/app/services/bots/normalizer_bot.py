from __future__ import annotations

from typing import Any

from app.services.bots.base import ShoppingBot
from app.services.data_store import store


class ProductNormalizerBot(ShoppingBot):
    name = "ProductNormalizerBot"
    bot_type = "ai_assisted"
    model_name = "gpt-4.1-mini"
    max_tokens = 250

    async def execute(self, input_data: dict[str, Any]) -> dict[str, Any]:
        seen: set[str] = set()
        normalized = []
        for record in input_data["raw_results"]:
            product_id = record["product_id"]
            if product_id in seen:
                continue
            product = store.get_product(product_id)
            if product:
                normalized.append(product.model_copy(deep=True))
                seen.add(product_id)
        return {"normalized_count": len(normalized), "products": [item.model_dump() for item in normalized]}

    def fallback(self, input_data: dict[str, Any], error: Exception) -> Any:
        return {"normalized_count": 0, "products": []}
