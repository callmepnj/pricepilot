from __future__ import annotations

from typing import Any

from app.services.bots.base import ShoppingBot
from app.services.data_store import store


class MarketplacePlannerBot(ShoppingBot):
    name = "MarketplacePlannerBot"
    bot_type = "deterministic"

    async def execute(self, input_data: dict[str, Any]) -> dict[str, Any]:
        category = input_data.get("category")
        if category == "Grocery":
            bots = ["JioMartBot", "BigBasketBot", "BlinkitBot", "ZeptoBot", "SwiggyInstamartBot"]
            marketplaces = ["jiomart", "bigbasket", "blinkit", "zepto", "swiggy_instamart"]
            reason = "Grocery search"
        elif category == "Beauty":
            bots = ["NykaaBot", "AmazonBot", "FlipkartBot", "MyntraBot"]
            marketplaces = ["nykaa", "amazon", "flipkart", "myntra"]
            reason = "Beauty search"
        elif category == "Fashion" or category == "Sports":
            bots = ["MyntraBot", "AjioBot", "FlipkartBot", "AmazonBot"]
            marketplaces = ["myntra", "ajio", "flipkart", "amazon"]
            reason = "Fashion or sports search"
        elif category == "Home":
            bots = ["AmazonBot", "FlipkartBot", "CromaBot", "RelianceDigitalBot"]
            marketplaces = ["amazon", "flipkart", "croma", "reliance_digital"]
            reason = "Home appliance search"
        else:
            bots = ["AmazonBot", "FlipkartBot", "CromaBot", "RelianceDigitalBot", "JioMartBot"]
            marketplaces = ["amazon", "flipkart", "croma", "reliance_digital", "jiomart"]
            reason = "Electronics or general retail search"

        enabled_marketplaces = [
            marketplace for marketplace in marketplaces if store.connector_configs.get(marketplace, {}).get("enabled", True)
        ]
        enabled_bots = [bot for bot, marketplace in zip(bots, marketplaces) if marketplace in enabled_marketplaces]
        return {"selected_bots": enabled_bots, "marketplaces": enabled_marketplaces, "reason": reason}

    def fallback(self, input_data: dict[str, Any], error: Exception) -> Any:
        return {"selected_bots": ["AmazonBot", "FlipkartBot"], "marketplaces": ["amazon", "flipkart"], "reason": "Fallback plan"}
