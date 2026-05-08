from __future__ import annotations

from statistics import mean

from app.schemas.common import ProductSummary


class PriceIntelligenceService:
    def summarize(self, product: ProductSummary) -> dict:
        prices = [point.price for point in product.price_history]
        current = min(offer.price for offer in product.offers)
        highest = max(prices)
        lowest = min(prices)
        average = round(mean(prices), 2)
        fake_discount_risk = "low" if product.best_offer.discount_percentage < 55 else "medium"
        return {
            "current_price": current,
            "lowest_price_7_days": lowest,
            "lowest_price_30_days": lowest,
            "lowest_price_90_days": lowest,
            "average_price_30_days": average,
            "highest_price_30_days": highest,
            "price_drop_percentage": round(((highest - current) / highest) * 100, 2),
            "price_volatility": round(highest - lowest, 2),
            "is_good_time_to_buy": current <= average,
            "fake_discount_risk": fake_discount_risk,
            "recommendation": "Buy now" if current <= average else "Track price",
        }


price_intelligence_service = PriceIntelligenceService()
