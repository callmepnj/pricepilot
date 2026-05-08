from fastapi.testclient import TestClient

from app.main import app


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
