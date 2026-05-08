from __future__ import annotations

from app.schemas.common import DealBreakdown, MarketplaceOffer, ProductSummary
from app.services.price_intelligence.service import price_intelligence_service


def _delivery_score(label: str) -> float:
    label_lower = label.lower()
    if "15 mins" in label_lower or "12 mins" in label_lower or "20 mins" in label_lower:
        return 100
    if "same day" in label_lower:
        return 92
    if "1 day" in label_lower:
        return 85
    if "2 days" in label_lower:
        return 72
    return 60


class DealScoringAgent:
    def score_offer(self, product: ProductSummary, offer: MarketplaceOffer) -> DealBreakdown:
        price_intel = price_intelligence_service.summarize(product)
        current_prices = [candidate.price for candidate in product.offers]
        max_price = max(current_prices)
        min_price = min(current_prices)
        spread = max(max_price - min_price, 1)
        price_score = max(60, round(100 - ((offer.price - min_price) / spread) * 40, 2))
        rating_score = round((offer.rating / 5) * 100, 2)
        review_confidence = min(100, 35 + (offer.review_count / 100))
        delivery_score = _delivery_score(offer.delivery_time)
        seller_score = offer.seller_trust_score
        return_policy_score = 92 if "7-day" in offer.return_policy else 60
        warranty_score = 90 if "1 year" in offer.warranty.lower() else 50
        history_score = 88 if price_intel["is_good_time_to_buy"] else 70
        final_score = round(
            price_score * 0.25
            + rating_score * 0.15
            + review_confidence * 0.10
            + delivery_score * 0.10
            + seller_score * 0.15
            + return_policy_score * 0.10
            + warranty_score * 0.05
            + history_score * 0.10,
            2,
        )
        return DealBreakdown(
            deal_score=final_score,
            label="Best Overall Deal" if offer.price == min_price else "Best Value",
            explanation="Transparent composite score using price, trust, rating, delivery, returns, warranty, and price history.",
            price_score=price_score,
            rating_score=rating_score,
            review_confidence=round(review_confidence, 2),
            delivery_score=delivery_score,
            seller_score=seller_score,
            return_policy_score=return_policy_score,
            warranty_score=warranty_score,
            price_history_score=history_score,
        )

    def rank_products(self, products: list[ProductSummary], sort: str) -> list[ProductSummary]:
        ranked: list[ProductSummary] = []
        for product in products:
            scored_offers: list[MarketplaceOffer] = []
            for offer in product.offers:
                enriched = offer.model_copy(deep=True)
                enriched.deal = self.score_offer(product, enriched)
                badges = []
                if offer.price == min(candidate.price for candidate in product.offers):
                    badges.append("Lowest Price")
                if "same day" in offer.delivery_time.lower() or "mins" in offer.delivery_time.lower():
                    badges.append("Fastest Delivery")
                if offer.rating >= max(candidate.rating for candidate in product.offers):
                    badges.append("Highest Rated")
                if offer.seller_trust_score >= 88:
                    badges.append("Trusted Seller")
                if enriched.deal.deal_score >= 85:
                    badges.append("Best Overall Deal")
                enriched.badges = badges
                scored_offers.append(enriched)
            ranked_product = product.model_copy(deep=True)
            ranked_product.offers = sorted(scored_offers, key=lambda item: item.deal.deal_score if item.deal else 0, reverse=True)
            ranked_product.best_offer = ranked_product.offers[0]
            ranked.append(ranked_product)
        key_map = {
            "lowest_price": lambda p: min(offer.price for offer in p.offers) * -1,
            "highest_rating": lambda p: p.best_offer.rating,
            "fastest_delivery": lambda p: p.best_offer.deal.delivery_score if p.best_offer.deal else 0,
            "highest_discount": lambda p: p.best_offer.discount_percentage,
            "best_seller_trust": lambda p: p.best_offer.seller_trust_score,
            "best_value": lambda p: p.best_offer.deal.deal_score if p.best_offer.deal else 0,
            "best_deal": lambda p: p.best_offer.deal.deal_score if p.best_offer.deal else 0,
        }
        reverse = sort != "lowest_price"
        sort_key = key_map.get(sort, key_map["best_deal"])
        return sorted(ranked, key=sort_key, reverse=reverse)


deal_scoring_agent = DealScoringAgent()
