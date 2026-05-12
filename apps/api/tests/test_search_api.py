from fastapi.testclient import TestClient

from app.main import app
from app.services.connectors.mock_connector import MockConnector


client = TestClient(app)


def test_search_returns_products_and_trace() -> None:
    response = client.post(
        "/api/search",
        json={"query": "iPhone 15 128GB black", "sort": "best_deal", "filters": {}},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["products"]
    assert payload["agent_trace_id"]
    assert payload["normalized_query"]["model"] == "iPhone 15"


def test_marketplace_filter_scopes_offers_and_facets() -> None:
    response = client.post(
        "/api/search",
        json={"query": "iPhone 15 128GB black", "sort": "best_deal", "filters": {"marketplaces": ["amazon"]}},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["products"]
    assert payload["facets"]["marketplaces"] == ["amazon"]
    for product in payload["products"]:
        assert product["best_offer"]["marketplace"] == "amazon"
        assert all(offer["marketplace"] == "amazon" for offer in product["offers"])


def test_marketplace_bot_failure_returns_partial_results(monkeypatch) -> None:
    original_search = MockConnector.search_products

    async def flaky_search(self, query, filters, pincode):
        if self.name == "amazon":
            raise RuntimeError("amazon connector unavailable")
        return await original_search(self, query, filters, pincode)

    monkeypatch.setattr(MockConnector, "search_products", flaky_search)

    response = client.post(
        "/api/search",
        json={"query": "iPhone 15 128GB black", "sort": "best_deal", "filters": {}},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["products"]
    assert any(item.startswith("amazon:") for item in payload["partial_failures"])
