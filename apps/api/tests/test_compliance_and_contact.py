from fastapi.testclient import TestClient

from app.core.auth import create_admin_token
from app.main import app


client = TestClient(app)


def auth_headers() -> dict[str, str]:
    return {"Authorization": f"Bearer {create_admin_token('admin@deallens.ai')}"}


def test_compliance_pages_load() -> None:
    response = client.get("/api/compliance/pages")
    assert response.status_code == 200
    assert response.json()["pages"]


def test_contact_form_validation_and_sanitization() -> None:
    response = client.post(
        "/api/contact",
        json={
            "name": "Tester",
            "email": "tester@example.com",
            "subject": "Hello",
            "message": "<script>alert(1)</script>",
            "category": "support",
        },
    )
    assert response.status_code == 200
    assert "<script>" not in response.json()["message"]


def test_compliance_page_update_requires_admin() -> None:
    unauthorized = client.patch("/api/admin/compliance/pages/privacy-policy", json={"status": "draft"})
    assert unauthorized.status_code == 401
    authorized = client.patch(
        "/api/admin/compliance/pages/privacy-policy",
        headers=auth_headers(),
        json={"status": "published", "content_version": "v2"},
    )
    assert authorized.status_code == 200
    assert authorized.json()["content_version"] == "v2"
