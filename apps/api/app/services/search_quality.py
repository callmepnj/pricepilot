from __future__ import annotations

import re
from dataclasses import dataclass
from math import inf
from urllib.parse import urlparse

from app.schemas.common import MarketplaceOffer, ProductSummary


VERIFIED_PRICE_SOURCES = {"official_api", "affiliate_api", "partner_feed", "merchant_upload", "manual_csv"}
MARKETPLACE_PRIORITY = {
    "amazon": 0,
    "flipkart": 1,
    "croma": 2,
    "reliance_digital": 3,
    "myntra": 4,
    "ajio": 5,
    "nykaa": 6,
    "jiomart": 7,
    "bigbasket": 8,
    "blinkit": 9,
    "zepto": 10,
}


def parse_price(value: object) -> float | None:
    if value is None:
        return None
    if isinstance(value, int | float):
        return float(value) if value >= 0 else None
    if isinstance(value, str):
        cleaned = re.sub(r"[^\d.]", "", value)
        if not cleaned:
            return None
        try:
            return float(cleaned)
        except ValueError:
            return None
    return None


def _tokens(text: str) -> set[str]:
    return {token for token in re.findall(r"[a-z0-9]+", text.lower()) if len(token) > 1}


def _token_similarity(query: str, title: str) -> float:
    query_tokens = _tokens(query)
    title_tokens = _tokens(title)
    if not query_tokens or not title_tokens:
        return 0.0
    return len(query_tokens & title_tokens) / len(query_tokens | title_tokens)


def _contains_all(text: str, value: str | None) -> float:
    if not value:
        return 1.0
    return 1.0 if value.lower() in text.lower() else 0.0


def _valid_product_url(marketplace: str, url: str) -> bool:
    try:
        parsed = urlparse(url)
    except Exception:
        return False
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return False
    host = parsed.netloc.lower()
    path = parsed.path.lower()
    marketplace = marketplace.lower()
    if marketplace == "amazon":
        return host in {"amazon.in", "www.amazon.in"} and ("/dp/" in path or re.search(r"/[^/]+/dp/", path) is not None)
    if marketplace == "flipkart":
        return "flipkart.com" in host and "/p/" in path
    if marketplace == "myntra":
        return "myntra.com" in host and path.count("/") >= 2
    if marketplace == "ajio":
        return "ajio.com" in host and "/p/" in path
    if marketplace == "jiomart":
        return "jiomart.com" in host and "/p/" in path
    if marketplace == "croma":
        return "croma.com" in host and "/p/" in path
    if marketplace == "reliance_digital":
        return "reliancedigital.in" in host and "/p/" in path
    return "example.com" not in host


def _match_label(score: float) -> str:
    if score >= 0.90:
        return "Exact Match"
    if score >= 0.75:
        return "Likely Match"
    if score >= 0.55:
        return "Similar Product"
    if score >= 0.35:
        return "Possible Match"
    return "Hidden Low Confidence"


def _placeholder_for(category: str, subcategory: str | None = None) -> str:
    key = (subcategory or category or "product").lower()
    if "mobile" in key or "phone" in key:
        return "/images/placeholders/mobile.svg"
    if "laptop" in key:
        return "/images/placeholders/laptop.svg"
    if "shoe" in key:
        return "/images/placeholders/shoes.svg"
    if "grocery" in key or "staple" in key:
        return "/images/placeholders/grocery.svg"
    if "beauty" in key or "skin" in key or "hair" in key:
        return "/images/placeholders/beauty.svg"
    if "electronics" in key or "audio" in key:
        return "/images/placeholders/electronics.svg"
    return "/images/placeholders/product.svg"


def resolve_image(product: ProductSummary) -> tuple[str, str, bool, bool]:
    image_url = product.image_url
    if image_url.startswith("https://placehold.co/") or image_url.startswith("/images/"):
        return image_url, "approved_placeholder", True, False
    if image_url.startswith("https://"):
        return image_url, "provided_metadata", False, False
    return _placeholder_for(product.category, product.subcategory), "category_placeholder", False, True


@dataclass(frozen=True)
class AccuracyResult:
    accuracy_score: float
    similarity_score: float
    confidence: float
    match_label: str
    rejection_reason: str | None
    reasons: dict[str, float | str | bool]


class ProductAccuracyValidator:
    minimum_score = 0.35

    def validate(self, product: ProductSummary, query: str, intent: dict) -> AccuracyResult:
        title = f"{product.canonical_title} {product.brand} {product.model} {' '.join(product.tags)}"
        brand_match = _contains_all(title, intent.get("brand"))
        model_match = _contains_all(title, intent.get("model"))
        category_match = 1.0 if not intent.get("category") or intent.get("category") == product.category else 0.0
        title_similarity = _token_similarity(query, title)
        variant_parts = [intent.get("color"), intent.get("storage"), intent.get("size"), intent.get("quantity")]
        variant_values = [_contains_all(title, part) for part in variant_parts if part]
        variant_match = sum(variant_values) / len(variant_values) if variant_values else 1.0
        url_valid = 1.0 if any(_valid_product_url(offer.marketplace, offer.product_url) for offer in product.offers) else 0.0
        data_quality = max((1.0 if offer.data_source in VERIFIED_PRICE_SOURCES else 0.7 if not offer.is_demo_data else 0.45 for offer in product.offers), default=0.0)
        score = round(
            brand_match * 0.20
            + model_match * 0.25
            + category_match * 0.15
            + title_similarity * 0.20
            + variant_match * 0.10
            + url_valid * 0.05
            + data_quality * 0.05,
            4,
        )
        if category_match == 0.0 and title_similarity < 0.15:
            score = min(score, 0.30)
        label = _match_label(score)
        rejection = None if score >= self.minimum_score else "Below minimum relevance threshold"
        return AccuracyResult(
            accuracy_score=score,
            similarity_score=round(title_similarity, 4),
            confidence=score,
            match_label=label,
            rejection_reason=rejection,
            reasons={
                "brand_match": brand_match,
                "model_match": model_match,
                "category_match": category_match,
                "title_similarity": round(title_similarity, 4),
                "variant_match": round(variant_match, 4),
                "marketplace_url_valid": bool(url_valid),
                "data_source_quality": round(data_quality, 4),
            },
        )

    def apply(self, products: list[ProductSummary], query: str, intent: dict, show_loose_matches: bool = False) -> tuple[list[ProductSummary], list[dict]]:
        accepted: list[ProductSummary] = []
        decisions: list[dict] = []
        for product in products:
            result = self.validate(product, query, intent)
            enriched = product.model_copy(deep=True)
            image_url, image_source, image_verified, fallback_used = resolve_image(enriched)
            enriched.image_url = image_url
            enriched.image_source = image_source
            enriched.image_verified = image_verified
            enriched.accuracy_score = result.accuracy_score
            enriched.similarity_score = result.similarity_score
            enriched.confidence = result.confidence
            enriched.match_label = result.match_label
            enriched.rejection_reason = result.rejection_reason
            enriched.price_source = self._best_price_source(enriched)
            enriched.ranking_reason = f"{result.match_label}: accuracy {result.accuracy_score:.2f}, similarity {result.similarity_score:.2f}"
            enriched.offers = [self.enrich_offer(offer) for offer in enriched.offers]
            enriched.best_offer = self.enrich_offer(enriched.best_offer)
            decision = {
                "product_id": product.id,
                "title": product.canonical_title,
                "marketplace": enriched.best_offer.marketplace,
                "accuracy_score": result.accuracy_score,
                "similarity_score": result.similarity_score,
                "match_label": result.match_label,
                "rejection_reason": result.rejection_reason,
                "image_source": image_source,
                "image_fallback_used": fallback_used,
                "reasons": result.reasons,
            }
            decisions.append(decision)
            if show_loose_matches or not result.rejection_reason:
                accepted.append(enriched)
        return accepted, decisions

    def enrich_offer(self, offer: MarketplaceOffer) -> MarketplaceOffer:
        enriched = offer.model_copy(deep=True)
        price = parse_price(enriched.price)
        verified = enriched.data_source in VERIFIED_PRICE_SOURCES
        enriched.price_verified = verified
        enriched.rating_verified = verified
        enriched.stock_verified = verified
        if enriched.is_demo_data:
            enriched.price_label = "Demo price"
            enriched.rating_label = "Demo rating"
            enriched.source_label = "Mock/demo data"
            enriched.verification_source = "mock"
        elif verified and price is not None:
            enriched.price_label = "Verified price"
            enriched.rating_label = "Verified rating"
            enriched.source_label = str(enriched.data_source)
            enriched.verification_source = str(enriched.data_source)
        elif price is not None:
            enriched.price_label = "Possible price"
            enriched.rating_label = "Possible rating"
            enriched.source_label = "Unverified marketplace metadata"
            enriched.verification_source = "unverified"
        else:
            enriched.price_label = "Price available on seller website"
            enriched.rating_label = "Rating unavailable"
            enriched.source_label = "Seller website"
            enriched.verification_source = "missing"
        return enriched

    @staticmethod
    def _best_price_source(product: ProductSummary) -> str:
        if any(offer.price_verified for offer in product.offers):
            return "verified"
        if any(parse_price(offer.price) is not None for offer in product.offers):
            return "unverified_or_demo"
        return "missing"


def marketplace_priority(marketplace: str) -> int:
    return MARKETPLACE_PRIORITY.get(marketplace.lower(), 99)


def lowest_price_key(product: ProductSummary) -> tuple:
    prices = [parse_price(offer.price) for offer in product.offers]
    valid_prices = [price for price in prices if price is not None]
    min_price = min(valid_prices) if valid_prices else inf
    has_verified = any(offer.price_verified for offer in product.offers if parse_price(offer.price) is not None)
    rating = max((offer.rating for offer in product.offers if offer.rating_verified), default=0)
    deal_score = max((offer.deal.deal_score for offer in product.offers if offer.deal), default=0)
    priority = min((marketplace_priority(offer.marketplace) for offer in product.offers), default=99)
    return (min_price, 0 if has_verified else 1, -product.accuracy_score, -product.similarity_score, -rating, -deal_score, priority)


product_accuracy_validator = ProductAccuracyValidator()
