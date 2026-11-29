from fastapi.testclient import TestClient
from src.main import app
import src.main as main

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_chat_success(monkeypatch):
    def fake_response(message):
        return "This is a fake AI response."

    monkeypatch.setattr(
        main,
        "generate_response",
        fake_response
    )

    response = client.post(
        "/api/chat",
        json={"message": "Hello AI"}
    )

    assert response.status_code == 200
    assert response.json()["response"] == "This is a fake AI response."


def test_chat_empty_message():
    response = client.post(
        "/api/chat",
        json={"message": ""}
    )

    assert response.status_code == 422


def test_chat_wrong_type():
    response = client.post(
        "/api/chat",
        json={"message": 12345}
    )

    assert response.status_code == 422