from app.services.data_store import store
from app.services.deal_scoring import deal_scoring_agent


def test_deal_scoring_enriches_best_offer() -> None:
    product = store.get_product("prod-iphone-15-128-black")
    assert product is not None
    ranked = deal_scoring_agent.rank_products([product], "best_deal")
    assert ranked[0].best_offer.deal is not None
    assert ranked[0].best_offer.deal.deal_score > 0
