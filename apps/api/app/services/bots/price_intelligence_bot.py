from __future__ import annotations

from typing import Any

from app.schemas.common import ProductSummary
from app.services.bots.base import ShoppingBot
from app.services.price_intelligence.service import price_intelligence_service


class PriceIntelligenceBot(ShoppingBot):
    name = "PriceIntelligenceBot"
    bot_type = "deterministic"

    async def execute(self, input_data: dict[str, Any]) -> dict[str, Any]:
        product = ProductSummary.model_validate(input_data["product"])
        return price_intelligence_service.summarize(product)

    def fallback(self, input_data: dict[str, Any], error: Exception) -> Any:
        return {
            "current_price": 0,
            "lowest_price_30_days": 0,
            "average_price_30_days": 0,
            "highest_price_30_days": 0,
            "is_good_time_to_buy": False,
            "fake_discount_risk": "unknown",
            "recommendation": "Track price",
        }
