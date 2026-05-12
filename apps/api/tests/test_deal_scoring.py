from app.services.data_store import store
from app.services.deal_scoring import deal_scoring_agent


def test_deal_scoring_enriches_best_offer() -> None:
    product = store.get_product("prod-iphone-15-128-black")
    assert product is not None
    ranked = deal_scoring_agent.rank_products([product], "best_deal")
    assert ranked[0].best_offer.deal is not None
    assert ranked[0].best_offer.deal.deal_score > 0


def test_lowest_price_sort_ascending() -> None:
    iphone = store.get_product("prod-iphone-15-128-black")
    galaxy = store.get_product("prod-samsung-s24-black")
    macbook = store.get_product("prod-macbook-air-m3")
    assert iphone is not None and galaxy is not None and macbook is not None

    ranked = deal_scoring_agent.rank_products([iphone, galaxy, macbook], "lowest_price")
    minimums = [min(offer.price for offer in product.offers) for product in ranked if product.offers]
    assert minimums == sorted(minimums)


def test_missing_price_goes_last() -> None:
    valid = store.get_product("prod-iphone-15-128-black")
    missing = store.get_product("prod-samsung-s24-black")
    assert valid is not None and missing is not None

    missing_prices = missing.model_copy(deep=True)
    missing_prices.id = "prod-missing-price"
    missing_prices.offers = []

    ranked = deal_scoring_agent.rank_products([missing_prices, valid], "lowest_price")
    assert ranked[-1].id == "prod-missing-price"


def test_lowest_price_tie_uses_deal_score() -> None:
    lower_quality = store.get_product("prod-iphone-15-128-black")
    higher_quality = store.get_product("prod-samsung-s24-black")
    assert lower_quality is not None and higher_quality is not None

    low_clone = lower_quality.model_copy(deep=True)
    low_clone.id = "prod-tie-low-score"
    low_clone.offers = [
        offer.model_copy(update={"price": 50000, "rating": 4.0, "seller_trust_score": 80, "review_count": 1200})
        for offer in low_clone.offers
    ]
    low_clone.best_offer = low_clone.offers[0]

    high_clone = higher_quality.model_copy(deep=True)
    high_clone.id = "prod-tie-high-score"
    high_clone.offers = [
        offer.model_copy(update={"price": 50000, "rating": 4.9, "seller_trust_score": 94, "review_count": 5600})
        for offer in high_clone.offers
    ]
    high_clone.best_offer = high_clone.offers[0]

    ranked = deal_scoring_agent.rank_products([low_clone, high_clone], "lowest_price")
    assert ranked[0].id == "prod-tie-high-score"
