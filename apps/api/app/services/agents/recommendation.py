from app.schemas.common import ProductSummary
from app.schemas.search import QueryIntent


class RecommendationAgent:
    def choose(self, intent: QueryIntent, ranked_products: list[ProductSummary]) -> dict:
        if not ranked_products:
            return {"highlights": [], "reasoning": "No products matched strongly enough."}
        top = ranked_products[0]
        return {
            "highlights": [
                {"product_id": top.id, "reason": f"Top ranked for {intent.intent} with strong offer quality."}
            ],
            "reasoning": f"{top.canonical_title} surfaced first because its best offer balanced price, rating, delivery, and seller trust.",
        }


recommendation_agent = RecommendationAgent()
