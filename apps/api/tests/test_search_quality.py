from fastapi.testclient import TestClient

from app.main import app
from app.services.data_store import store
from app.services.deal_scoring import deal_scoring_agent
from app.services.search_quality import parse_price, product_accuracy_validator, resolve_image


client = TestClient(app)


def test_price_parser_handles_rupee_format() -> None:
    assert parse_price("₹61,999") == 61999


def test_price_parser_handles_commas() -> None:
    assert parse_price("1,23,456") == 123456


def test_accuracy_validator_rejects_irrelevant_product() -> None:
    iphone = store.get_product("prod-iphone-15-128-black")
    assert iphone is not None
    result = product_accuracy_validator.validate(
        iphone,
        "atta 10kg lowest price",
        {"category": "Grocery", "brand": None, "model": None, "quantity": "10kg"},
    )
    assert result.rejection_reason is not None


def test_accuracy_validator_accepts_exact_match() -> None:
    iphone = store.get_product("prod-iphone-15-128-black")
    assert iphone is not None
    result = product_accuracy_validator.validate(
        iphone,
        "iPhone 15 128GB black",
        {"category": "Electronics", "brand": "Apple", "model": "iPhone 15", "storage": "128GB", "color": "Black"},
    )
    assert result.accuracy_score >= 0.75
    assert result.match_label in {"Likely Match", "Exact Match"}


def test_similarity_exact_match_highest() -> None:
    iphone = store.get_product("prod-iphone-15-128-black")
    shoes = store.get_product("prod-nike-pegasus")
    assert iphone is not None and shoes is not None
    iphone_score = product_accuracy_validator.validate(
        iphone,
        "iPhone 15 128GB black",
        {"category": "Electronics", "brand": "Apple", "model": "iPhone 15", "storage": "128GB", "color": "Black"},
    )
    shoes_score = product_accuracy_validator.validate(
        shoes,
        "iPhone 15 128GB black",
        {"category": "Electronics", "brand": "Apple", "model": "iPhone 15", "storage": "128GB", "color": "Black"},
    )
    assert iphone_score.similarity_score > shoes_score.similarity_score


def test_verified_price_ranks_above_unverified_when_close() -> None:
    iphone = store.get_product("prod-iphone-15-128-black")
    galaxy = store.get_product("prod-samsung-s24-black")
    assert iphone is not None and galaxy is not None

    verified = iphone.model_copy(deep=True)
    verified.id = "prod-verified-close"
    verified.accuracy_score = 0.90
    verified.similarity_score = 0.90
    verified.offers = [verified.offers[0].model_copy(update={"price": 62000, "price_verified": True, "data_source": "official_api"})]
    verified.best_offer = verified.offers[0]

    unverified = galaxy.model_copy(deep=True)
    unverified.id = "prod-unverified-close"
    unverified.accuracy_score = 0.90
    unverified.similarity_score = 0.90
    unverified.offers = [unverified.offers[0].model_copy(update={"price": 62000, "price_verified": False, "data_source": "mock"})]
    unverified.best_offer = unverified.offers[0]

    ranked = deal_scoring_agent.rank_products([unverified, verified], "lowest_price")
    assert ranked[0].id == "prod-verified-close"


def test_lowest_price_tie_uses_similarity_score() -> None:
    iphone = store.get_product("prod-iphone-15-128-black")
    galaxy = store.get_product("prod-samsung-s24-black")
    assert iphone is not None and galaxy is not None

    high_similarity = iphone.model_copy(deep=True)
    high_similarity.id = "prod-high-similarity"
    high_similarity.accuracy_score = 0.90
    high_similarity.similarity_score = 0.95
    high_similarity.offers = [high_similarity.offers[0].model_copy(update={"price": 60000, "price_verified": True})]
    high_similarity.best_offer = high_similarity.offers[0]

    low_similarity = galaxy.model_copy(deep=True)
    low_similarity.id = "prod-low-similarity"
    low_similarity.accuracy_score = 0.90
    low_similarity.similarity_score = 0.60
    low_similarity.offers = [low_similarity.offers[0].model_copy(update={"price": 60000, "price_verified": True})]
    low_similarity.best_offer = low_similarity.offers[0]

    ranked = deal_scoring_agent.rank_products([low_similarity, high_similarity], "lowest_price")
    assert ranked[0].id == "prod-high-similarity"


def test_image_resolver_uses_valid_image() -> None:
    iphone = store.get_product("prod-iphone-15-128-black")
    assert iphone is not None
    image_url, _, verified, fallback = resolve_image(iphone)
    assert image_url.startswith("https://placehold.co")
    assert verified is True
    assert fallback is False


def test_image_resolver_uses_placeholder_when_missing() -> None:
    iphone = store.get_product("prod-iphone-15-128-black")
    assert iphone is not None
    clone = iphone.model_copy(deep=True)
    clone.image_url = ""
    image_url, _, verified, fallback = resolve_image(clone)
    assert image_url.startswith("/images/placeholders/")
    assert verified is False
    assert fallback is True


def test_price_unverified_for_live_discovery() -> None:
    iphone = store.get_product("prod-iphone-15-128-black")
    assert iphone is not None
    offer = iphone.offers[0].model_copy(update={"data_source": "no_affiliate", "is_demo_data": False})
    enriched = product_accuracy_validator.enrich_offer(offer)
    assert enriched.price_verified is False
    assert enriched.price_label == "Possible price"


def test_verified_price_for_official_api() -> None:
    iphone = store.get_product("prod-iphone-15-128-black")
    assert iphone is not None
    offer = iphone.offers[0].model_copy(update={"data_source": "official_api", "is_demo_data": False})
    enriched = product_accuracy_validator.enrich_offer(offer)
    assert enriched.price_verified is True
    assert enriched.price_label == "Verified price"


def test_search_response_has_accuracy_score_and_image_url() -> None:
    response = client.post("/api/search", json={"query": "iPhone 15 128GB black", "sort": "best_match", "filters": {}})
    assert response.status_code == 200
    payload = response.json()
    product = payload["products"][0]
    result = payload["results"][0]
    assert product["accuracy_score"] > 0
    assert product["similarity_score"] > 0
    assert product["image_url"]
    assert product["match_label"]
    assert product["best_offer"]["price_label"]
    assert payload["success"] is True
    assert payload["trace_id"] == payload["agent_trace_id"]
    assert result["accuracy_score"] > 0
    assert result["resolved_buy_url"].startswith("http")


def test_multiple_offers_grouped_correctly() -> None:
    response = client.post("/api/search", json={"query": "iPhone 15 128GB black", "sort": "best_deal", "filters": {}})
    assert response.status_code == 200
    group = response.json()["groups"][0]
    assert group["group_id"] == "prod-iphone-15-128-black"
    assert group["offer_count"] >= 3
    assert "amazon" in group["marketplaces"]
    assert "flipkart" in group["marketplaces"]


def test_product_group_lowest_price_uses_min_offer() -> None:
    response = client.post("/api/search", json={"query": "iPhone 15 128GB black", "sort": "best_deal", "filters": {}})
    group = response.json()["groups"][0]
    prices = [offer["price"] for offer in group["offers"] if offer["price"] is not None]
    assert group["lowest_price"] == min(prices)


def test_valid_price_creates_price_snapshot_and_history_series() -> None:
    response = client.post("/api/search", json={"query": "iPhone 15 128GB black", "sort": "best_deal", "filters": {}})
    group_id = response.json()["groups"][0]["group_id"]
    history = client.get(f"/api/price-history/{group_id}")
    assert history.status_code == 200
    payload = history.json()
    assert payload["success"] is True
    assert payload["series"]
    assert payload["lowest_price"] is not None


def test_duplicate_recent_price_snapshot_is_skipped() -> None:
    product = store.get_product("prod-iphone-15-128-black")
    assert product is not None
    before = len(store.price_snapshots)
    store.record_price_snapshot(product, product.offers[0])
    after_first = len(store.price_snapshots)
    store.record_price_snapshot(product, product.offers[0])
    after_second = len(store.price_snapshots)
    assert after_first == before + 1 or after_first == before
    assert after_second == after_first


def test_agent_state_records_ranking_reason() -> None:
    response = client.post("/api/search", json={"query": "iPhone 15 128GB black", "sort": "lowest_price", "filters": {}})
    trace_id = response.json()["agent_trace_id"]
    trace = client.get(f"/api/agent-state/{trace_id}").json()
    rank_step = next(step for step in trace["bot_runs"] if step["step_name"] == "rank_products")
    assert rank_step["output_json"]["ranking_reasons"][0]["reason_shown"]
