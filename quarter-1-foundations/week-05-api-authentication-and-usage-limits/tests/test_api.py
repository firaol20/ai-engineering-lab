from datetime import date, timedelta

from fastapi.testclient import TestClient
import pytest

import src.main as main
from src.services.api_key_service import APIKeyStore, get_api_key_store, parse_api_keys
from src.services.quota_service import QuotaTracker, get_quota_tracker
from src.services.rate_limit_service import SlidingWindowRateLimiter, get_rate_limiter

client = TestClient(main.app)


class FakeClock:
    def __init__(self, initial: float = 100.0) -> None:
        self.now = initial

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


class FakeDateProvider:
    def __init__(self, initial: date = date(2026, 12, 14)) -> None:
        self.today = initial

    def __call__(self) -> date:
        return self.today

    def advance_days(self, days: int) -> None:
        self.today += timedelta(days=days)


@pytest.fixture(autouse=True)
def reset_dependencies(monkeypatch):
    clock = FakeClock()
    date_provider = FakeDateProvider()
    store = APIKeyStore({"free-key": "free", "pro-key": "pro"})
    limiter = SlidingWindowRateLimiter(
        tier_limits={"free": 2, "pro": 5},
        window_seconds=60,
        clock=clock,
    )
    tracker = QuotaTracker(
        tier_quotas={"free": 3, "pro": 10},
        date_provider=date_provider,
    )

    main.app.dependency_overrides[get_api_key_store] = lambda: store
    main.app.dependency_overrides[get_rate_limiter] = lambda: limiter
    main.app.dependency_overrides[get_quota_tracker] = lambda: tracker

    monkeypatch.setattr(main, "generate_response", lambda msg: f"Echo: {msg}")

    yield {
        "clock": clock,
        "date_provider": date_provider,
        "store": store,
        "limiter": limiter,
        "tracker": tracker,
    }

    main.app.dependency_overrides.clear()


def test_health_endpoint_is_public():
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_parse_api_keys_formats():
    parsed = parse_api_keys("key1:free, key2:PRO, key3, invalid_tier_key:enterprise")
    assert parsed == {
        "key1": "free",
        "key2": "pro",
        "key3": "free",
        "invalid_tier_key": "free",
    }


def test_chat_missing_api_key():
    response = client.post("/api/chat", json={"message": "Hello"})

    assert response.status_code == 401
    assert response.json()["detail"] == "Missing API key."


def test_chat_invalid_api_key():
    response = client.post(
        "/api/chat",
        headers={"X-API-Key": "wrong-key"},
        json={"message": "Hello"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid API key."


def test_chat_unconfigured_api_keys():
    main.app.dependency_overrides[get_api_key_store] = lambda: APIKeyStore({})

    response = client.post(
        "/api/chat",
        headers={"X-API-Key": "free-key"},
        json={"message": "Hello"},
    )

    assert response.status_code == 503
    assert response.json()["detail"] == "API authentication is not configured."


def test_chat_success_sets_rate_limit_and_quota_headers():
    response = client.post(
        "/api/chat",
        headers={"X-API-Key": "free-key"},
        json={"message": "Hello AI"},
    )

    assert response.status_code == 200
    assert response.json() == {"response": "Echo: Hello AI"}
    assert response.headers["X-RateLimit-Limit"] == "2"
    assert response.headers["X-RateLimit-Remaining"] == "1"
    assert response.headers["X-Quota-Limit"] == "3"
    assert response.headers["X-Quota-Remaining"] == "2"


def test_chat_validation_errors():
    empty_resp = client.post(
        "/api/chat",
        headers={"X-API-Key": "free-key"},
        json={"message": ""},
    )
    assert empty_resp.status_code == 422

    wrong_type_resp = client.post(
        "/api/chat",
        headers={"X-API-Key": "free-key"},
        json={"message": 12345},
    )
    assert wrong_type_resp.status_code == 422


def test_rate_limiting_blocks_and_recovers_after_window(reset_dependencies):
    clock: FakeClock = reset_dependencies["clock"]

    for _ in range(2):
        ok_resp = client.post(
            "/api/chat",
            headers={"X-API-Key": "free-key"},
            json={"message": "Hi"},
        )
        assert ok_resp.status_code == 200

    blocked_resp = client.post(
        "/api/chat",
        headers={"X-API-Key": "free-key"},
        json={"message": "Hi again"},
    )
    assert blocked_resp.status_code == 429
    assert blocked_resp.json()["detail"] == "Rate limit exceeded. Please retry later."
    assert int(blocked_resp.headers["Retry-After"]) > 0
    assert blocked_resp.headers["X-RateLimit-Remaining"] == "0"

    # Rate-limited request must not consume daily quota (still 1 remaining out of 3)
    usage_resp = client.get("/api/usage", headers={"X-API-Key": "free-key"})
    assert usage_resp.status_code == 200
    assert usage_resp.json()["quota"]["used"] == 2
    assert usage_resp.json()["quota"]["remaining"] == 1

    # Advance past the 60s window
    clock.advance(61.0)
    recovered_resp = client.post(
        "/api/chat",
        headers={"X-API-Key": "free-key"},
        json={"message": "Recovered"},
    )
    assert recovered_resp.status_code == 200


def test_quota_enforced_and_resets_next_day(reset_dependencies):
    clock: FakeClock = reset_dependencies["clock"]
    date_provider: FakeDateProvider = reset_dependencies["date_provider"]

    # Free tier quota is 3, rate limit is 2 per 60s
    for i in range(3):
        if i == 2:
            clock.advance(61.0)
        resp = client.post(
            "/api/chat",
            headers={"X-API-Key": "free-key"},
            json={"message": f"msg {i}"},
        )
        assert resp.status_code == 200

    # 4th request hits daily quota even after rate-limit window resets
    clock.advance(61.0)
    quota_exceeded = client.post(
        "/api/chat",
        headers={"X-API-Key": "free-key"},
        json={"message": "over quota"},
    )
    assert quota_exceeded.status_code == 429
    assert quota_exceeded.json()["detail"] == "Daily usage quota exceeded."
    assert quota_exceeded.headers["X-Quota-Remaining"] == "0"

    # Other API key is unaffected
    pro_resp = client.post(
        "/api/chat",
        headers={"X-API-Key": "pro-key"},
        json={"message": "pro request"},
    )
    assert pro_resp.status_code == 200

    # Next UTC day resets quota for free-key
    date_provider.advance_days(1)
    next_day_resp = client.post(
        "/api/chat",
        headers={"X-API-Key": "free-key"},
        json={"message": "fresh day"},
    )
    assert next_day_resp.status_code == 200
    assert next_day_resp.headers["X-Quota-Remaining"] == "2"


def test_usage_endpoint_requires_auth_and_reports_limits():
    unauth = client.get("/api/usage")
    assert unauth.status_code == 401

    usage = client.get("/api/usage", headers={"X-API-Key": "pro-key"})
    assert usage.status_code == 200
    assert usage.json() == {
        "tier": "pro",
        "quota": {
            "limit": 10,
            "used": 0,
            "remaining": 10,
            "reset_date": "2026-12-15",
        },
        "rate_limit": {
            "limit": 5,
            "remaining": 5,
            "window_seconds": 60,
            "reset_after_seconds": 0,
        },
    }
