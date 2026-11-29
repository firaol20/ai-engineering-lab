# LLM REST API

A REST API built with FastAPI that integrates an LLM through OpenRouter. This project demonstrates API design, request validation, service separation, error handling, and automated testing.

## Features

- FastAPI REST API
- AI-powered chat endpoint using OpenRouter
- Request validation with Pydantic
- Health-check endpoint
- Structured error handling
- Automated tests using pytest
- Separation of routes, schemas, and services

## Architecture

```text
Client
  |
  v
FastAPI API
  |
  v
Request Validation
  |
  v
LLM Service
  |
  v
OpenRouter API
  |
  v
AI Response
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Check API health |
| POST | `/api/chat` | Generate an AI response |

## Technologies

- Python 3.12
- FastAPI
- Uvicorn
- Pydantic
- HTTPX
- OpenRouter
- Pytest

## Project Structure

```text
week-03-llm-rest-api/
├── src/
│   ├── main.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── chat.py
│   └── services/
│       ├── __init__.py
│       └── llm_service.py
├── tests/
│   ├── __init__.py
│   └── test_api.py
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/firaol20/ai-engineering-lab.git
```

Navigate to this project folder:

```bash
cd ai-engineering-lab/quarter-1-foundations/week-03-llm-rest-api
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

Create a `.env` file in the project root:

```env
OPENROUTER_API_KEY=your_api_key
OPENROUTER_MODEL=your_model_name
```

Replace the placeholders with your actual configuration.

### 5. Run the API

```bash
python -m uvicorn src.main:app --reload
```

### 6. Explore the API

- Health endpoint: http://127.0.0.1:8000/api/health
- Interactive API documentation: http://127.0.0.1:8000/docs

## Example Request

`POST /api/chat`

```json
{
  "message": "Explain AI Engineering"
}
```

## Example Response

```json
{
  "response": "AI Engineering involves building practical applications powered by AI models..."
}
```

## Testing

Run automated tests:

```bash
python -m pytest -v
```

Tests cover:

- Health-check functionality
- Successful chat requests
- Empty-message validation
- Incorrect message types

## Security

- API keys are stored in environment variables.
- `.env` is excluded from Git.
- Request input is validated before processing.

## Learning Objectives

This project was built as part of a 52-week AI Engineering learning journey to practice:

- REST API fundamentals
- Backend architecture and separation of concerns
- HTTP status codes
- FastAPI
- Pydantic request validation
- LLM API integration
- Error handling
- Automated testing
- Documentation

---

**Week 03 — AI Engineering Lab**
