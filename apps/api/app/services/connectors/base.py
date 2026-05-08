from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class MarketplaceConnector(ABC):
    name: str
    country: str = "IN"
    supports_text_search: bool = True
    supports_image_search: bool = False
    supports_pincode: bool = False
    supports_affiliate_links: bool = True
    supports_realtime_price: bool = True
    supports_price_history: bool = True
    auth_type: str = "mock"
    rate_limit: int = 30
    mode: str = "mock"

    @abstractmethod
    async def search_products(self, query: str, filters: dict[str, Any], pincode: str | None) -> list[dict[str, Any]]:
        raise NotImplementedError

    @abstractmethod
    async def get_product_details(self, external_product_id: str) -> dict[str, Any] | None:
        raise NotImplementedError

    @abstractmethod
    async def health_check(self) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def normalize_response(self, records: list[dict[str, Any]]) -> list[dict[str, Any]]:
        raise NotImplementedError
