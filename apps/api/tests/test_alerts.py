from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_create_alert() -> None:
    response = client.post(
        "/api/alerts",
        json={"product_id": "prod-iphone-15-128-black", "target_price": 68000, "notification_type": "email"},
    )
    assert response.status_code == 200
    assert response.json()["product_id"] == "prod-iphone-15-128-black"
