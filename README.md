# AI Engineering Lab

A 52-week, project-based journey to becoming a Full-Stack AI Engineer.

This repository documents my journey of learning AI Engineering through hands-on projects, experimentation, testing, and building practical AI-powered software systems.

My focus is on engineering useful applications powered by AI, including LLM applications, retrieval-augmented generation (RAG), AI agents, intelligent automation, and production-oriented AI systems.

Rather than learning AI only through theory, this lab emphasizes building, testing, evaluating, documenting, and continuously improving real software.

---

## Completed Projects

### Quarter 1 - Foundations

| Week | Project | Description | Status |
|---|---|---|---|
| 01 | [AI CLI Assistant](quarter-1-foundations/week-01-cli-ai-assistant/) | Python CLI assistant with LLM integration, conversation history, context management, and streaming responses. | Completed |
| 02 | [Prompt Testing Playground](quarter-1-foundations/week-02-prompt-testing-playground/) | Compare system prompts using structured test cases, manual evaluation, safety gates, latency, and token measurements. | Completed |
| 03 | [LLM REST API](quarter-1-foundations/week-03-llm-rest-api/) | FastAPI backend with LLM integration, request validation, structured error handling, and automated API tests. | Completed |
| 04 | [AI Service Containerization](quarter-1-foundations/week-04-ai-service-containerization/) | Package the AI-powered FastAPI service using Docker, build custom images, run containers, configure environment variables, and manage container lifecycles. | Completed |
| 05 | [API Authentication and Usage Limits](quarter-1-foundations/week-05-api-authentication-and-usage-limits/) | Secure the AI API with API key authentication, tier-based sliding-window rate limiting, daily usage quotas, usage tracking, and automated tests. | Completed |
| 06 | [Background AI Job Processor](quarter-1-foundations/week-06-background-ai-job-processor/) | Build an asynchronous task-processing system using FastAPI, Celery, and Redis, with background workers, job status tracking, result retrieval, and automatic retries. | Completed |

---

## Skills and Technologies

### Programming Languages
- Python
- JavaScript

### Backend Development
- FastAPI
- REST API Development
- HTTP and HTTP Status Codes
- Pydantic
- HTTPX
- Request Validation
- API Error Handling
- Uvicorn
- Dependency Injection
- API Authentication
- Asynchronous Task Processing
- Background Workers
- Job Queues and Job Lifecycle Management

### AI Engineering
- Large Language Models (LLMs)
- Prompt Engineering
- LLM API Integration
- Prompt Evaluation
- Context Window Management
- Conversation Memory
- Streaming Responses
- AI Application Architecture
- Prompt Injection and Safety Testing
- AI Service Integration
- AI Background Task Processing

### Security and API Management
- API Key Authentication
- Secure API Key Validation
- HMAC Constant-Time Comparison
- Environment-Based Configuration
- HTTP Authentication Headers
- Rate Limiting
- Sliding-Window Rate Limiting
- Daily Usage Quotas
- Tier-Based API Access
- Usage Tracking

### Testing and Evaluation
- Pytest
- API Testing
- Prompt Testing
- Structured Test Cases
- Input Validation
- Error Handling
- Mocking and Monkeypatching
- Deterministic Testing
- Rate Limit and Quota Testing
- Background Task Testing

### Containerization and Infrastructure
- Docker
- Docker Images and Containers
- Dockerfile
- Docker Compose
- Dockerignore
- Container Port Mapping
- Environment Variable Configuration
- Container Lifecycle Management
- Container Logs
- Redis
- Celery
- Message Brokers
- Task Queues
- Task Status and Result Backends
- Automatic Task Retries
- Retry Backoff

### Tools and Platforms
- Git and GitHub
- OpenRouter API
- Python-dotenv
- JSON
- Cursor
- Docker Desktop
- SQLite
- Redis CLI

---

## 52-Week Roadmap

| Quarter | Focus | Weeks |
|---|---|---|
| Q1 | Software Engineering for AI | 01–13 |
| Q2 | RAG and Retrieval Systems | 14–26 |
| Q3 | AI Agents and Automation | 27–39 |
| Q4 | Production AI Engineering | 40–52 |

The roadmap is designed to build progressively, with projects developing from foundational AI applications into more advanced, reliable, and production-oriented systems.

### Roadmap Highlights

- **Q1 – Foundations:** Backend development, LLM integration, testing, API security, asynchronous processing, and AI application infrastructure.
- **Q2 – RAG and Retrieval Systems:** Document processing, embeddings, vector databases, search, reranking, and retrieval-augmented generation.
- **Q3 – AI Agents and Automation:** Function calling, agent workflows, tool use, memory, guardrails, and automation.
- **Q4 – Production AI Engineering:** Full-stack AI applications, deployment, security, performance, evaluation, and a final capstone project.

---

## Weekly Engineering Workflow

Each project follows an engineering-focused workflow:

1. Understand the problem.
2. Define objectives and hypotheses.
3. Explore concepts and technologies.
4. Design the architecture.
5. Build a working solution.
6. Test and evaluate the implementation.
7. Measure performance and compare approaches where applicable.
8. Document results, failures, and lessons learned.

---

## Project Quality Standards

Every project aims to follow these engineering standards:

- Clear problem statement and objectives.
- Organized and maintainable source code.
- Separation of concerns and modular architecture where appropriate.
- Reproducible setup instructions.
- Tests and evaluation methodology.
- Measured results where applicable.
- Documented architecture.
- Error handling and validation.
- Limitations and future improvements.

---

## Repository Structure

```text
ai-engineering-lab/
|
|-- quarter-1-foundations/
|   |
|   |-- week-01-cli-ai-assistant/
|   |
|   |-- week-02-prompt-testing-playground/
|   |
|   |-- week-03-llm-rest-api/
|   |
|   |-- week-04-ai-service-containerization/
|   |
|   |-- week-05-api-authentication-and-usage-limits/
|   |
|   |-- week-06-background-ai-job-processor/
|   |
|   |-- ...
|
|-- quarter-2-rag/
|   |
|   |-- ...
|
|-- quarter-3-agents/
|   |
|   |-- ...
|
|-- quarter-4-production/
|   |
|   |-- ...
|
|-- docs/
|
|-- README.md
|-- roadmap.json
|-- setup.py
```

The repository structure evolves as new projects and experiments are completed.

---

## Engineering Principles

- Learn concepts before relying on abstractions.
- Build practical solutions instead of only consuming tutorials.
- Test AI systems rather than assuming their outputs are correct.
- Prioritize reliability, safety, and maintainability.
- Document experiments, failures, and improvements.
- Treat AI systems as software engineering systems, not just model prompts.
- Understand the infrastructure behind AI-powered applications.
- Prefer measurable results over assumptions.

---

## Long-Term Goal

Build the engineering skills needed to design, develop, evaluate, integrate, and deploy reliable AI-powered software products.

This repository serves as my practical learning record, experimentation lab, and growing AI Engineering portfolio.

---

**Learning by building. Engineering through experimentation.**