from __future__ import annotations

from statistics import mean

from app.schemas.common import ProductSummary


class PriceIntelligenceService:
    def summarize(self, product: ProductSummary) -> dict:
        current_prices = [offer.price for offer in product.offers if offer.price is not None]
        history_prices = [point.price for point in product.price_history]
        if not current_prices:
            current_prices = [0]
        if not history_prices:
            history_prices = current_prices.copy()
        current = min(current_prices)
        highest = max(history_prices)
        lowest = min(history_prices)
        average = round(mean(history_prices), 2)
        discount_reference = product.best_offer.discount_percentage if product.offers else 0
        fake_discount_risk = "low" if discount_reference < 55 else "medium"
        return {
            "current_price": current,
            "lowest_price_7_days": lowest,
            "lowest_price_30_days": lowest,
            "lowest_price_90_days": lowest,
            "average_price_30_days": average,
            "highest_price_30_days": highest,
            "price_drop_percentage": round(((highest - current) / highest) * 100, 2) if highest else 0,
            "price_volatility": round(highest - lowest, 2),
            "is_good_time_to_buy": current <= average,
            "fake_discount_risk": fake_discount_risk,
            "recommendation": "Buy now" if current <= average else "Track price",
        }


price_intelligence_service = PriceIntelligenceService()
