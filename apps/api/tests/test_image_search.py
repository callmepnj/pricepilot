from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_image_search_rejects_invalid_file_type() -> None:
    response = client.post(
        "/api/image-search",
        files={"image": ("example.txt", b"not-an-image", "text/plain")},
    )
    assert response.status_code == 400


def test_image_search_rejects_empty_file() -> None:
    response = client.post(
        "/api/image-search",
        files={"image": ("empty.png", b"", "image/png")},
    )
    assert response.status_code == 400
