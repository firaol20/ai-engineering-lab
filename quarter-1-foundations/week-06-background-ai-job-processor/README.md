# Background AI Job Processor

A background job processing system built with **FastAPI, Celery, and Redis**. It allows applications to submit time-consuming AI tasks asynchronously, track their execution status, and retrieve their results without keeping HTTP requests waiting.

## Overview

AI operations such as LLM generation, document processing, and data analysis can take several seconds or longer.

Executing these operations directly inside an API request can lead to slow responses and timeouts.

This project solves that problem using asynchronous background processing.

The API accepts a task, submits it to Celery through Redis, and immediately returns a unique Job ID. A separate Celery worker processes the task while clients can check its status and retrieve the result.

## Architecture

```mermaid
flowchart TD
    A[Client] -->|POST /api/jobs| B[FastAPI]
    B -->|Submit task| C[Redis Broker]
    B -->|Return Job ID| A
    C --> D[Celery Worker]
    D -->|Execute task| E[AI Task]
    E -->|Store status and result| F[Redis Result Backend]
    A -->|GET job status/result| B
    B -->|Read task information| F
```

### Component responsibilities

| Component | Responsibility |
|---|---|
| FastAPI | Provides REST API endpoints |
| Celery | Manages background task execution |
| Redis Broker | Queues tasks waiting for workers |
| Celery Worker | Executes background tasks |
| Redis Result Backend | Stores task states and results |
| Pydantic | Validates request and response data |
| Docker Compose | Runs Redis locally |

## Technologies

- Python 3.12+
- FastAPI
- Celery
- Redis
- Docker and Docker Compose
- Pydantic Settings
- Pytest
- HTTPX

## Project Structure

```text
week-06-background-ai-job-processor/
│
├── src/
│   ├── __init__.py
│   ├── main.py
│   │
│   ├── api/
│   │   ├── __init__.py
│   │   └── jobs.py
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   ├── celery_app.py
│   │   └── config.py
│   │
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── job.py
│   │
│   └── tasks/
│       ├── __init__.py
│       └── ai_tasks.py
│
├── tests/
│   ├── __init__.py
│   └── test_jobs.py
│
├── .env.example
├── .gitignore
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/firaol20/ai-engineering-lab.git
```

Navigate to the Week 6 project:

```bash
cd ai-engineering-lab/quarter-1-foundations/week-06-background-ai-job-processor
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows Git Bash:

```bash
source .venv/Scripts/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file using `.env.example` as a template.

```env
REDIS_URL=redis://localhost:6379/0
```

### 5. Start Redis

Make sure Docker Desktop is running.

```bash
docker compose up -d
```

Verify Redis:

```bash
docker exec -it week6-redis redis-cli ping
```

Expected output:

```text
PONG
```

### 6. Start the Celery worker

Open a separate terminal, activate the virtual environment, and run:

```bash
celery -A src.core.celery_app:celery_app worker --loglevel=info --pool=solo
```

The `solo` worker pool is used for local Windows development.

### 7. Start the FastAPI server

Open another terminal, activate the virtual environment, and run:

```bash
uvicorn src.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Root endpoint |
| GET | `/health` | Health check |
| POST | `/api/jobs` | Submit a background task |
| GET | `/api/jobs/{job_id}` | Check task status |
| GET | `/api/jobs/{job_id}/result` | Retrieve task result or error |

### Submit a Job

**POST** `/api/jobs`

Request:

```json
{
  "prompt": "Explain how RAG works"
}
```

Response:

```json
{
  "job_id": "generated-job-id",
  "status": "PENDING",
  "message": "Your AI job has been submitted."
}
```

The API returns HTTP `202 Accepted` without waiting for the background operation to finish.

### Check Job Status

**GET** `/api/jobs/{job_id}`

Example response:

```json
{
  "job_id": "generated-job-id",
  "status": "SUCCESS"
}
```

### Retrieve Job Result

**GET** `/api/jobs/{job_id}/result`

Example response:

```json
{
  "job_id": "generated-job-id",
  "status": "SUCCESS",
  "result": {
    "prompt": "Explain how RAG works",
    "response": "Simulated AI response for: Explain how RAG works",
    "status": "completed"
  },
  "error": null
}
```

## Task Lifecycle

1. A client submits a job through the FastAPI endpoint.
2. FastAPI sends the task to Celery.
3. Celery places the task in the Redis message queue.
4. A worker retrieves and executes the task.
5. Celery stores the task state and result in Redis.
6. The client checks the job status and retrieves its result.

### Supported Task States

- `PENDING` — Task is waiting or its state is not yet known.
- `STARTED` — Task execution has started.
- `PROGRESS` — Task reports intermediate progress.
- `SUCCESS` — Task completed successfully.
- `FAILURE` — Task execution failed.
- `RETRY` — Task is waiting for another execution attempt.

## Error Handling and Retries

The background task includes automatic retry configuration.

- Maximum retries: 3
- Exponential backoff: Enabled
- Retry jitter: Enabled
- Maximum backoff delay: 60 seconds

The API also supports reporting failed task results.

> The current retry configuration is intentionally broad for learning. A production implementation should retry only appropriate temporary errors.

## Testing

Run the automated test suite:

```bash
python -m pytest tests/ -v
```

The tests cover:

- Root and health endpoints.
- Background job submission.
- Empty prompt validation.
- Job status retrieval.
- Successful result retrieval.
- Failed job result reporting.

Celery operations are mocked in the API tests, so a running Redis server and worker are not required to execute the test suite.

## Current Implementation

The current background task simulates an AI operation using a five-second delay.

It demonstrates the complete asynchronous processing workflow without requiring an external AI provider or API key.

The system is structured so that the simulated operation can later be replaced with real AI tasks such as:

- LLM text generation.
- Document processing.
- RAG pipeline execution.
- Large-scale data analysis.
- Other long-running AI operations.

## Future Improvements

- Integrate a real LLM provider.
- Add persistent application-level job records.
- Add authentication and authorization.
- Add job cancellation.
- Add progress tracking.
- Add structured logging and monitoring.
- Improve error classification and retry policies.
- Add production deployment configuration.

## Learning Outcomes

Through this project, I practiced:

- Synchronous versus asynchronous processing.
- Background job architecture.
- Message queues and Redis.
- Celery workers and task execution.
- Job lifecycle and status tracking.
- Retry strategies and exponential backoff.
- FastAPI REST API integration.
- Automated testing with Pytest.
- Environment-based configuration.
- Docker Compose for local infrastructure.

---

**Part of the AI Engineering Lab — a 52-week, project-based journey toward becoming a Full-Stack AI Engineer.**

GitHub: [firaol20/ai-engineering-lab](https://github.com/firaol20/ai-engineering-lab)