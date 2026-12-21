from fastapi.testclient import TestClient

from src.main import app
import src.api.jobs as jobs


client = TestClient(app)


class FakeTask:
    """Simulates a Celery task returned after submission."""

    id = "test-job-123"


class FakeResult:
    """Simulates a Celery task result."""

    def __init__(self, state="SUCCESS", result=None):
        self.state = state
        self.result = result

    def successful(self):
        return self.state == "SUCCESS"


def test_root():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["message"] == (
        "AI Background Job Processor is running"
    )


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_create_job(monkeypatch):
    # Replace Celery submission with a fake task
    monkeypatch.setattr(
        jobs.process_ai_task,
        "delay",
        lambda prompt: FakeTask(),
    )

    response = client.post(
        "/api/jobs",
        json={"prompt": "Explain RAG"},
    )

    assert response.status_code == 202
    assert response.json()["job_id"] == "test-job-123"
    assert response.json()["status"] == "PENDING"


def test_create_job_with_empty_prompt():
    response = client.post(
        "/api/jobs",
        json={"prompt": ""},
    )

    assert response.status_code == 422


def test_get_job_status(monkeypatch):
    # Simulate a task currently processing
    monkeypatch.setattr(
        jobs,
        "AsyncResult",
        lambda job_id, app: FakeResult(state="PROGRESS"),
    )

    response = client.get("/api/jobs/test-job-123")

    assert response.status_code == 200
    assert response.json()["job_id"] == "test-job-123"
    assert response.json()["status"] == "PROGRESS"


def test_get_job_result(monkeypatch):
    fake_data = {
        "prompt": "Explain RAG",
        "response": "RAG combines retrieval and generation.",
        "status": "completed",
    }

    monkeypatch.setattr(
        jobs,
        "AsyncResult",
        lambda job_id, app: FakeResult(
            state="SUCCESS",
            result=fake_data,
        ),
    )

    response = client.get(
        "/api/jobs/test-job-123/result"
    )

    assert response.status_code == 200
    assert response.json()["status"] == "SUCCESS"
    assert response.json()["result"] == fake_data


def test_get_failed_job_result(monkeypatch):
    fake_error = "AI provider connection failed"

    monkeypatch.setattr(
        jobs,
        "AsyncResult",
        lambda job_id, app: FakeResult(
            state="FAILURE",
            result=Exception(fake_error),
        ),
    )

    response = client.get(
        "/api/jobs/test-job-123/result"
    )

    assert response.status_code == 200
    assert response.json()["status"] == "FAILURE"
    assert response.json()["result"] is None
    assert response.json()["error"] == fake_error