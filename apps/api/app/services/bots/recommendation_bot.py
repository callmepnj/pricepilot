from __future__ import annotations

from typing import Any

from app.services.bots.base import ShoppingBot


class RecommendationBot(ShoppingBot):
    name = "RecommendationBot"
    bot_type = "full_ai"
    model_name = "gpt-4.1-mini"
    max_tokens = 300

    async def execute(self, input_data: dict[str, Any]) -> dict[str, Any]:
        ranked = input_data["ranked_products"]
        if not ranked:
            return {"highlights": [], "reasoning": "No products matched strongly enough."}
        top = ranked[0]
        return {
            "highlights": [{"product_id": top["id"], "reason": f"Top ranked for {input_data['intent']} with strong offer quality."}],
            "reasoning": f"{top['canonical_title']} surfaced first because its best offer balanced price, rating, delivery, seller trust, and price history.",
        }

    def fallback(self, input_data: dict[str, Any], error: Exception) -> Any:
        return {"highlights": [], "reasoning": "Ranked products returned without extra AI explanation."}
