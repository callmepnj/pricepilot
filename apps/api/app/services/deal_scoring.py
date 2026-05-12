from __future__ import annotations

from app.schemas.common import DealBreakdown, MarketplaceOffer, ProductSummary
from app.services.price_intelligence.service import price_intelligence_service
from app.services.search_quality import lowest_price_key, marketplace_priority, parse_price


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
    @staticmethod
    def _offer_prices(product: ProductSummary, fallback_price: float) -> list[float]:
        prices = [candidate.price for candidate in product.offers if candidate.price is not None]
        return prices or [fallback_price]

    @staticmethod
    def _deal_score(offer: MarketplaceOffer) -> float:
        return offer.deal.deal_score if offer.deal else 0

    @staticmethod
    def _min_price(offers: list[MarketplaceOffer]) -> float:
        prices = [parse_price(offer.price) for offer in offers]
        valid_prices = [price for price in prices if price is not None]
        return min(valid_prices) if valid_prices else float("inf")

    @staticmethod
    def _max_rating(offers: list[MarketplaceOffer]) -> float:
        return max((offer.rating for offer in offers), default=0)

    @staticmethod
    def _max_discount(offers: list[MarketplaceOffer]) -> float:
        return max((offer.discount_percentage for offer in offers), default=0)

    @staticmethod
    def _max_seller_trust(offers: list[MarketplaceOffer]) -> float:
        return max((offer.seller_trust_score for offer in offers), default=0)

    @staticmethod
    def _fastest_delivery_score(offers: list[MarketplaceOffer]) -> float:
        return max((_delivery_score(offer.delivery_time) for offer in offers), default=0)

    def _product_deal_score(self, product: ProductSummary) -> float:
        return max((self._deal_score(offer) for offer in product.offers), default=0)

    def score_offer(self, product: ProductSummary, offer: MarketplaceOffer) -> DealBreakdown:
        price_intel = price_intelligence_service.summarize(product)
        current_prices = self._offer_prices(product, offer.price)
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
            if not product.offers:
                ranked.append(product.model_copy(deep=True))
                continue
            scored_offers: list[MarketplaceOffer] = []
            cheapest_price = self._min_price(product.offers)
            highest_rating = self._max_rating(product.offers)
            for offer in product.offers:
                enriched = offer.model_copy(deep=True)
                enriched.deal = self.score_offer(product, enriched)
                badges = []
                if offer.price == cheapest_price:
                    badges.append("Lowest Price")
                if "same day" in offer.delivery_time.lower() or "mins" in offer.delivery_time.lower():
                    badges.append("Fastest Delivery")
                if offer.rating >= highest_rating:
                    badges.append("Highest Rated")
                if offer.seller_trust_score >= 88:
                    badges.append("Trusted Seller")
                if enriched.deal.deal_score >= 85:
                    badges.append("Best Overall Deal")
                enriched.badges = badges
                scored_offers.append(enriched)
            ranked_product = product.model_copy(deep=True)
            ranked_product.offers = sorted(scored_offers, key=lambda item: (-self._deal_score(item), parse_price(item.price) or float("inf")))
            ranked_product.best_offer = ranked_product.offers[0]
            ranked.append(ranked_product)
        if sort == "lowest_price":
            for product in ranked:
                product.offers = sorted(
                    product.offers,
                    key=lambda offer: (
                        parse_price(offer.price) if parse_price(offer.price) is not None else float("inf"),
                        0 if offer.price_verified else 1,
                        -self._deal_score(offer),
                        marketplace_priority(offer.marketplace),
                    ),
                )
                if product.offers:
                    product.best_offer = product.offers[0]
            return sorted(ranked, key=lowest_price_key)
        if sort == "highest_rating":
            return sorted(ranked, key=lambda product: (-self._max_rating(product.offers), -self._product_deal_score(product)))
        if sort == "fastest_delivery":
            return sorted(ranked, key=lambda product: (-self._fastest_delivery_score(product.offers), -self._product_deal_score(product)))
        if sort == "highest_discount":
            return sorted(ranked, key=lambda product: (-self._max_discount(product.offers), -self._product_deal_score(product)))
        if sort == "best_seller_trust":
            return sorted(ranked, key=lambda product: (-self._max_seller_trust(product.offers), -self._product_deal_score(product)))
        return sorted(ranked, key=lambda product: -self._product_deal_score(product))


deal_scoring_agent = DealScoringAgent()
