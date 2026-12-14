# Week 05 — API Authentication and Usage Limits

## Overview

This project adds **API key authentication**, **sliding-window rate limiting**, and **daily usage quotas** to the containerized FastAPI + OpenRouter AI service built in Weeks 03–04.

## Learning Objectives

- Authenticate API clients using `X-API-Key` headers and constant-time key comparison (`hmac.compare_digest`).
- Support tiered API keys (`free` and `pro`) configured via environment variables.
- Implement a thread-safe sliding-window rate limiter with `Retry-After` and `X-RateLimit-*` headers.
- Track and enforce daily per-key usage quotas (`X-Quota-*` headers) with UTC daily resets.
- Expose a usage inspection endpoint (`GET /api/usage`) while keeping `GET /api/health` public for container health checks.
- Verify authentication, rate-limit, and quota behavior with deterministic `pytest` unit/API tests.

## Project Architecture

```text
Client
  |
  | HTTP Request (X-API-Key header)
  v
FastAPI Application
  |
  +-- GET /api/health  (Public)
  |
  +-- GET /api/usage   --> API Key Auth --> Quota & Rate-Limit Status
  |
  +-- POST /api/chat   --> API Key Auth (401 / 503)
                             |
                             v
                       Daily Quota Check (429)
                             |
                             v
                       Sliding-Window Rate Limiter (429 + Retry-After)
                             |
                             v
                       Consume Quota --> LLM Service (OpenRouter) --> AI Response
```

## Tech Stack

- Python 3.12
- FastAPI
- Uvicorn
- Pydantic
- HTTPX
- Python-dotenv
- Pytest
- Docker

## Project Structure

```text
week-05-api-authentication-and-usage-limits/
│
├── src/
│   ├── main.py
│   ├── schemas/
│   │   ├── chat.py
│   │   └── usage.py
│   └── services/
│       ├── api_key_service.py
│       ├── config.py
│       ├── llm_service.py
│       ├── quota_service.py
│       └── rate_limit_service.py
│
├── tests/
│   └── test_api.py
│
├── .env.example
├── .gitignore
├── .dockerignore
├── Dockerfile
├── requirements.txt
└── README.md
```

## Environment Configuration

Create a `.env` file using `.env.example` as a reference:

```env
OPENROUTER_API_KEY=your_api_key_here
OPENROUTER_MODEL=your_model_name_here

API_KEYS=dev-free-key:free,dev-pro-key:pro

RATE_LIMIT_REQUESTS=5
PRO_RATE_LIMIT_REQUESTS=20
RATE_LIMIT_WINDOW_SECONDS=60

FREE_DAILY_QUOTA=20
PRO_DAILY_QUOTA=200
```

Never commit your `.env` file or expose your API keys.

## Running Locally

```bash
uvicorn src.main:app --reload
```

Interactive Swagger UI is available at `http://localhost:8000/docs`. Use the **Authorize** button to set the `X-API-Key` header.

## Running with Docker

```bash
docker build -t ai-engineering-api:week5 .
docker run -d \
  --name ai-api-week5-container \
  -p 8001:8000 \
  --env-file .env \
  ai-engineering-api:week5
```

## Running Tests

```bash
pytest -v
```

## API Endpoints

| Method | Endpoint | Auth Required | Description |
|---|---|---|---|
| GET | `/api/health` | No | Checks API health |
| GET | `/api/usage` | Yes (`X-API-Key`) | Returns current tier, quota, and rate-limit status |
| POST | `/api/chat` | Yes (`X-API-Key`) | Generates an AI response subject to rate limits and daily quota |

### Response Headers on `/api/chat`

- `X-RateLimit-Limit` — Max requests allowed per window for the key's tier
- `X-RateLimit-Remaining` — Remaining requests in the current window
- `X-RateLimit-Reset` — Seconds until the oldest request in the window expires
- `Retry-After` — Seconds to wait before retrying (included on `429` rate-limit responses)
- `X-Quota-Limit` — Daily request quota for the key's tier
- `X-Quota-Remaining` — Remaining daily requests
- `X-Quota-Reset` — UTC ISO date when the daily quota resets

## Project Status

Week 05 — API Authentication and Usage Limits

**Status:** Completed

Part of my 52-week journey toward becoming a Full-Stack AI Engineer.

GitHub: https://github.com/firaol20/ai-engineering-lab
