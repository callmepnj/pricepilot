from __future__ import annotations

from app.schemas.common import ProductSummary
from app.services.data_store import store


class ProductNormalizationAgent:
    def normalize(self, raw_results: list[dict]) -> list[ProductSummary]:
        seen: set[str] = set()
        normalized: list[ProductSummary] = []
        for record in raw_results:
            product_id = record["product_id"]
            if product_id in seen:
                continue
            product = store.get_product(product_id)
            if product:
                normalized.append(product.model_copy(deep=True))
                seen.add(product_id)
        return normalized


product_normalization_agent = ProductNormalizationAgent()
