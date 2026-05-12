from fastapi.testclient import TestClient

from app.core.auth import create_admin_token
from app.main import app
from app.services.affiliate.link_service import amazon_affiliate_link_builder
from app.services.data_store import store


client = TestClient(app)


def admin_headers() -> dict[str, str]:
    return {"Authorization": f"Bearer {create_admin_token('admin@deallens.ai')}"}


def test_amazon_affiliate_tag_added() -> None:
    result = amazon_affiliate_link_builder.build("https://www.amazon.in/dp/B0CHX1W1XY", "pricepilot05f-21")
    assert result["affiliate_url"] == "https://www.amazon.in/dp/B0CHX1W1XY?tag=pricepilot05f-21"
    assert result["tag_applied"] is True


def test_amazon_existing_tag_replaced() -> None:
    result = amazon_affiliate_link_builder.build("https://www.amazon.in/dp/B0CHX1W1XY?tag=oldtag-21", "pricepilot05f-21")
    assert result["affiliate_url"] == "https://www.amazon.in/dp/B0CHX1W1XY?tag=pricepilot05f-21"


def test_amazon_preserves_existing_params() -> None:
    result = amazon_affiliate_link_builder.build("https://www.amazon.in/dp/B0CHX1W1XY?th=1", "pricepilot05f-21")
    assert result["affiliate_url"] == "https://www.amazon.in/dp/B0CHX1W1XY?th=1&tag=pricepilot05f-21"


def test_non_amazon_url_not_processed_by_amazon_builder() -> None:
    try:
        amazon_affiliate_link_builder.build("https://www.flipkart.com/example/p/itm123", "pricepilot05f-21")
    except ValueError as error:
        assert "Amazon India" in str(error)
    else:  # pragma: no cover
        raise AssertionError("Non-Amazon URL should not be processed")


def test_buy_resolver_uses_amazon_associates_for_amazon() -> None:
    response = client.post(
        "/api/affiliate/resolve",
        json={
            "trace_id": "trace-test-amazon",
            "product_id": "prod-iphone-15-128-black",
            "candidate_id": "offer-prod-iphone-15-128-black-amazon",
            "marketplace": "amazon",
            "original_url": "https://www.amazon.in/dp/B0CHX1W1XY",
            "source_page": "search",
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["clicked_url"] == "https://www.amazon.in/dp/B0CHX1W1XY?tag=pricepilot05f-21"
    assert payload["affiliate_network"] == "Amazon Associates"
    assert payload["mode"] == "amazon_associates"


def test_buy_resolver_uses_original_url_when_no_affiliate() -> None:
    response = client.post(
        "/api/affiliate/resolve",
        json={
            "product_id": "prod-iphone-15-128-black",
            "candidate_id": "flipkart-candidate",
            "marketplace": "flipkart",
            "original_url": "https://www.flipkart.com/example/p/itm123",
            "source_page": "search",
        },
    )
    assert response.status_code == 200
    assert response.json()["clicked_url"] == "https://www.flipkart.com/example/p/itm123"


def test_buy_resolver_uses_earnkaro_when_mapping_exists() -> None:
    original_url = "https://www.flipkart.com/example/p/itm123-earnkaro"
    earnkaro_url = "https://ekaro.in/enkr2026/test-profit-link"
    record = store.create_affiliate_link(
        {
            "marketplace": "flipkart",
            "original_url": original_url,
            "affiliate_network": "EarnKaro",
            "affiliate_url": earnkaro_url,
            "product_title": "Flipkart test product",
            "status": "active",
        }
    )
    response = client.post(
        "/api/affiliate/resolve",
        json={
            "product_id": "prod-iphone-15-128-black",
            "candidate_id": "flipkart-candidate",
            "marketplace": "flipkart",
            "original_url": original_url,
            "source_page": "search",
        },
    )
    assert response.status_code == 200
    assert response.json()["clicked_url"] == earnkaro_url
    assert response.json()["affiliate_network"] == "EarnKaro"
    assert store.find_affiliate_link("flipkart", original_url).original_url == record.original_url


def test_outbound_click_records_clicked_url_and_hashes_identifiers() -> None:
    response = client.post(
        "/api/outbound-click",
        headers={"x-forwarded-for": "127.0.0.1", "user-agent": "pytest-agent"},
        json={
            "trace_id": "trace-click",
            "product_id": "prod-iphone-15-128-black",
            "candidate_id": "offer-prod-iphone-15-128-black-amazon",
            "marketplace": "amazon",
            "original_url": "https://www.amazon.in/dp/B0CHX1W1XY",
            "affiliate_url": "https://www.amazon.in/dp/B0CHX1W1XY?tag=pricepilot05f-21",
            "clicked_url": "https://www.amazon.in/dp/B0CHX1W1XY?tag=pricepilot05f-21",
            "affiliate_network": "Amazon Associates",
            "source_page": "product",
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["clicked_url"].endswith("tag=pricepilot05f-21")
    assert payload["redirect_url"] == payload["clicked_url"]
    assert payload["ip_hash"] != "127.0.0.1"
    assert payload["user_agent_hash"] != "pytest-agent"


def test_invalid_url_rejected() -> None:
    response = client.post(
        "/api/affiliate/resolve",
        json={
            "product_id": "prod-iphone-15-128-black",
            "candidate_id": "offer-prod-iphone-15-128-black-amazon",
            "marketplace": "amazon",
            "original_url": "javascript:alert(1)",
            "source_page": "search",
        },
    )
    assert response.status_code == 400


def test_affiliate_url_stored_separately() -> None:
    original_url = "https://www.myntra.com/product/original"
    affiliate_url = "https://ekaro.in/enkr2026/myntra-profit"
    record = store.create_affiliate_link(
        {
            "marketplace": "myntra",
            "original_url": original_url,
            "affiliate_network": "EarnKaro",
            "affiliate_url": affiliate_url,
            "status": "active",
        }
    )
    assert record.original_url == original_url
    assert record.affiliate_url == affiliate_url


def test_agent_affiliate_log_created() -> None:
    before = len(store.agent_affiliate_logs)
    response = client.post(
        "/api/affiliate/resolve",
        json={
            "trace_id": "trace-affiliate-log",
            "product_id": "prod-iphone-15-128-black",
            "candidate_id": "offer-prod-iphone-15-128-black-amazon",
            "marketplace": "amazon",
            "original_url": "https://www.amazon.in/dp/B0CHX1W1XY",
            "source_page": "search",
        },
    )
    assert response.status_code == 200
    assert len(store.agent_affiliate_logs) > before
    assert store.agent_affiliate_logs[0]["marketplace"] == "amazon"


def test_admin_create_earnkaro_link() -> None:
    response = client.post(
        "/api/admin/affiliate-links",
        headers=admin_headers(),
        json={
            "marketplace": "ajio",
            "original_url": "https://www.ajio.com/example/p/itm123",
            "affiliate_network": "EarnKaro",
            "affiliate_url": "https://ekaro.in/enkr2026/ajio-profit",
            "product_title": "AJIO test",
            "status": "active",
        },
    )
    assert response.status_code == 200
    assert response.json()["affiliate_url"] == "https://ekaro.in/enkr2026/ajio-profit"


def test_admin_test_amazon_link() -> None:
    response = client.post(
        "/api/admin/affiliate-links/test",
        headers=admin_headers(),
        json={"marketplace": "amazon", "original_url": "https://www.amazon.in/dp/B0CHX1W1XY"},
    )
    assert response.status_code == 200
    assert response.json()["resolved_url"] == "https://www.amazon.in/dp/B0CHX1W1XY?tag=pricepilot05f-21"


def test_disabled_affiliate_mode_falls_back() -> None:
    original = store.connector_configs["amazon"].copy()
    store.connector_configs["amazon"]["mode"] = "disabled"
    store.connector_configs["amazon"]["enabled"] = False
    response = client.post(
        "/api/affiliate/resolve",
        json={
            "product_id": "prod-iphone-15-128-black",
            "candidate_id": "offer-prod-iphone-15-128-black-amazon",
            "marketplace": "amazon",
            "original_url": "https://www.amazon.in/dp/B0CHX1W1XY",
            "source_page": "search",
        },
    )
    assert response.status_code == 200
    assert response.json()["clicked_url"] == "https://www.amazon.in/dp/B0CHX1W1XY"
    assert response.json()["mode"] == "disabled"
    store.connector_configs["amazon"].update(original)
