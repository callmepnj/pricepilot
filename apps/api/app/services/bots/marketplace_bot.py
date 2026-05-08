from __future__ import annotations

from time import perf_counter
from typing import Any

from app.services.agent_state.recorder import recorder
from app.services.bots.base import ShoppingBot
from app.services.connectors.registry import get_connectors
from app.services.data_store import store


class MarketplaceBot(ShoppingBot):
    bot_type = "deterministic"

    def __init__(self, trace_id: str, marketplace: str, bot_name: str) -> None:
        super().__init__(trace_id)
        self.marketplace = marketplace
        self.name = bot_name
        self.connectors = get_connectors()

    async def execute(self, input_data: dict[str, Any]) -> dict[str, Any]:
        connector = self.connectors[self.marketplace]
        started = perf_counter()
        if self.marketplace in {"blinkit", "zepto"} and not input_data.get("pincode"):
            raise ValueError(f"{self.marketplace} requires pincode")
        records = await connector.search_products(input_data["query"], input_data.get("filters", {}), input_data.get("pincode"))
        recorder.record_connector_call(
            self.trace_id,
            self.marketplace,
            {"query": input_data["query"], "pincode": input_data.get("pincode")},
            {"raw_result_count": len(records)},
            200,
            int((perf_counter() - started) * 1000),
        )
        return {
            "marketplace": self.marketplace,
            "mode": store.connector_configs[self.marketplace]["mode"],
            "raw_result_count": len(records),
            "results": records,
        }

    def fallback(self, input_data: dict[str, Any], error: Exception) -> Any:
        return {"marketplace": self.marketplace, "mode": store.connector_configs[self.marketplace]["mode"], "raw_result_count": 0, "results": []}
