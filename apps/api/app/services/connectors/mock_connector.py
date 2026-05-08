from __future__ import annotations

from typing import Any

from app.services.connectors.base import MarketplaceConnector
from app.services.data_store import store


class MockConnector(MarketplaceConnector):
    def __init__(self, marketplace: str) -> None:
        self.name = marketplace
        self.supports_pincode = marketplace in {"jiomart", "bigbasket", "blinkit", "zepto", "swiggy_instamart", "local_store"}
        self.supports_image_search = marketplace in {"amazon", "flipkart", "myntra"}

    async def search_products(self, query: str, filters: dict[str, Any], pincode: str | None) -> list[dict[str, Any]]:
        q = query.lower()
        results: list[dict[str, Any]] = []
        for product in store.list_products():
            for offer in product.offers:
                if offer.marketplace != self.name:
                    continue
                searchable = " ".join(
                    [
                        product.canonical_title,
                        product.brand,
                        product.model,
                        product.category,
                        product.subcategory,
                        product.description,
                        " ".join(product.tags),
                    ]
                ).lower()
                if any(token in searchable for token in q.split()):
                    results.append(
                        {
                            "product_id": product.id,
                            "product": product.model_dump(),
                            "offer": offer.model_dump(),
                        }
                    )
                    break
        return results[:12]

    async def get_product_details(self, external_product_id: str) -> dict[str, Any] | None:
        for product in store.list_products():
            for offer in product.offers:
                if offer.marketplace_product_id == external_product_id:
                    return {"product": product.model_dump(), "offer": offer.model_dump()}
        return None

    async def health_check(self) -> dict[str, Any]:
        return {"marketplace": self.name, "status": "ok", "mode": "mock"}

    def normalize_response(self, records: list[dict[str, Any]]) -> list[dict[str, Any]]:
        return records
