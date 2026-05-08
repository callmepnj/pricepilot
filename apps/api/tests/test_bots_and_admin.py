import asyncio

from fastapi.testclient import TestClient

from app.core.auth import create_admin_token
from app.main import app
from app.services.bots.marketplace_planner_bot import MarketplacePlannerBot
from app.services.bots.marketplace_bot import MarketplaceBot
from app.services.bots.query_bot import QueryUnderstandingBot
from app.services.data_store import store


client = TestClient(app)


def auth_headers() -> dict[str, str]:
    return {"Authorization": f"Bearer {create_admin_token('admin@deallens.ai')}"}


def test_marketplace_planner_selects_electronics_bots() -> None:
    trace = store.create_trace("test electronics", "text")
    bot = MarketplacePlannerBot(trace.id)
    result = asyncio.run(bot.execute({"category": "Electronics"}))
    assert "AmazonBot" in result["selected_bots"]
    assert "FlipkartBot" in result["selected_bots"]


def test_query_understanding_extracts_storage() -> None:
    trace = store.create_trace("test iphone", "text")
    bot = QueryUnderstandingBot(trace.id)
    result = asyncio.run(bot.execute({"query": "iPhone 15 128GB black"}))
    assert result["storage"] == "128GB"
    assert result["model"] == "iPhone 15"


def test_grocery_quick_commerce_requires_pincode() -> None:
    trace = store.create_trace("test atta", "text")
    bot = MarketplaceBot(trace.id, "blinkit", "BlinkitBot")
    result = asyncio.run(bot.run({"query": "atta 10kg", "filters": {}, "pincode": None}))
    assert result["raw_result_count"] == 0


def test_admin_routes_require_auth() -> None:
    response = client.get("/api/admin/overview")
    assert response.status_code == 401


def test_admin_bots_dashboard_loads_with_auth() -> None:
    response = client.get("/api/admin/bots", headers=auth_headers())
    assert response.status_code == 200
    assert response.json()["bots"]


def test_integration_mode_can_be_updated() -> None:
    response = client.patch(
        "/api/admin/integration-modes/amazon",
        headers=auth_headers(),
        json={"mode": "mock", "enabled": True},
    )
    assert response.status_code == 200
    assert response.json()["mode"] == "mock"
    store.connector_configs["amazon"]["mode"] = "no_affiliate"


def test_search_trace_records_bot_runs() -> None:
    response = client.post("/api/search", json={"query": "iPhone 15 128GB black", "sort": "best_deal", "filters": {}})
    assert response.status_code == 200
    trace_id = response.json()["agent_trace_id"]
    trace_response = client.get(f"/api/agent-state/{trace_id}")
    assert trace_response.status_code == 200
    payload = trace_response.json()
    assert payload["bot_runs"]
    assert any(run["tokens_used"] is not None for run in payload["bot_runs"] if run["bot_type"] != "deterministic")
