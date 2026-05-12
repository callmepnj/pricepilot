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
        mode = store.connector_configs[self.marketplace]["mode"]
        if mode == "disabled":
            raise ValueError(f"{self.marketplace} is disabled")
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
            "mode": mode,
            "raw_result_count": len(records),
            "results": records,
        }

    def fallback(self, input_data: dict[str, Any], error: Exception) -> Any:
        message = str(error)
        error_code = "connector_failed"
        status_code = 502
        if "requires pincode" in message:
            error_code = "pincode_required"
            status_code = 400
        elif "disabled" in message:
            error_code = "disabled"
            status_code = 403
        recorder.record_connector_call(
            self.trace_id,
            self.marketplace,
            {"query": input_data.get("query"), "pincode": input_data.get("pincode")},
            {"raw_result_count": 0, "error_code": error_code},
            status_code,
            0,
            error_message=message,
        )
        return {
            "marketplace": self.marketplace,
            "mode": store.connector_configs[self.marketplace]["mode"],
            "raw_result_count": 0,
            "results": [],
            "partial_failure": f"{self.marketplace}:{error_code}",
            "error_message": message,
        }
