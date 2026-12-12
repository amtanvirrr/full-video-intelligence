from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_url_requires_rights_confirmation():
    response = client.post("/v1/analyze/url", json={
        "video_url": "https://www.youtube.com/watch?v=abc123",
        "confirm_rights": False,
    })
    assert response.status_code == 400


def test_upload_rejects_missing_rights_confirmation():
    response = client.post("/v1/analyze/upload", data={"confirm_rights": "false"})
    assert response.status_code == 400
