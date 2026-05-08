import os

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_affiliate_link_returns_original_url_without_affiliate_id() -> None:
    response = client.post(
        "/api/affiliate/generate-link",
        json={
            "marketplace": "amazon",
            "original_url": "https://example.com/amazon/prod",
            "product_id": "prod-iphone-15-128-black",
            "offer_id": "offer-prod-iphone-15-128-black-amazon",
            "source_page": "search",
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["affiliate_url"] == "https://example.com/amazon/prod"


def test_affiliate_link_creates_tracked_url_when_id_exists(monkeypatch) -> None:
    monkeypatch.setitem(os.environ, "AMAZON_AFFILIATE_TAG", "demo-tag")
    from app.services.data_store import store

    store.connector_configs["amazon"]["mode"] = "affiliate_only"
    response = client.post(
        "/api/affiliate/generate-link",
        json={
            "marketplace": "amazon",
            "original_url": "https://example.com/amazon/prod",
            "product_id": "prod-iphone-15-128-black",
            "offer_id": "offer-prod-iphone-15-128-black-amazon",
            "source_page": "search",
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert "aff=demo-tag" in payload["affiliate_url"]
    assert payload["tracking_id"] is not None
    store.connector_configs["amazon"]["mode"] = "no_affiliate"


def test_affiliate_link_rejects_invalid_url() -> None:
    response = client.post(
        "/api/affiliate/generate-link",
        json={
            "marketplace": "amazon",
            "original_url": "javascript:alert(1)",
            "product_id": "prod-iphone-15-128-black",
            "offer_id": "offer-prod-iphone-15-128-black-amazon",
            "source_page": "search",
        },
    )
    assert response.status_code == 400


def test_disabled_marketplace_does_not_generate_link() -> None:
    from app.services.data_store import store

    store.connector_configs["amazon"]["enabled"] = False
    response = client.post(
        "/api/affiliate/generate-link",
        json={
            "marketplace": "amazon",
            "original_url": "https://example.com/amazon/prod",
            "product_id": "prod-iphone-15-128-black",
            "offer_id": "offer-prod-iphone-15-128-black-amazon",
            "source_page": "search",
        },
    )
    assert response.status_code == 200
    assert response.json()["mode"] == "disabled"
    store.connector_configs["amazon"]["enabled"] = True


def test_outbound_click_hashes_ip_and_user_agent() -> None:
    response = client.post(
        "/api/outbound-click",
        headers={"x-forwarded-for": "127.0.0.1", "user-agent": "pytest"},
        json={
            "product_id": "prod-iphone-15-128-black",
            "offer_id": "offer-prod-iphone-15-128-black-amazon",
            "marketplace": "amazon",
            "original_url": "https://example.com/amazon/prod",
            "affiliate_url": "https://example.com/amazon/prod",
            "source_page": "product",
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["ip_hash"] != "127.0.0.1"
    assert payload["user_agent_hash"] != "pytest"
