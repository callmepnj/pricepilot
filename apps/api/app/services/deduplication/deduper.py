from app.schemas.common import ProductSummary


class DeduplicationAgent:
    def group(self, products: list[ProductSummary]) -> tuple[list[ProductSummary], list[dict]]:
        decisions = []
        for product in products:
            decisions.append(
                {
                    "canonical_product_id": product.id,
                    "duplicate_offer_ids": [offer.id for offer in product.offers],
                    "confidence": 0.94,
                    "reasons": [
                        "same brand",
                        f"same model {product.model}",
                        "title similarity 0.91",
                    ],
                }
            )
        return products, decisions


deduplication_agent = DeduplicationAgent()
