# Week 04 — AI Service Containerization

## Overview

This project demonstrates how to package an existing AI-powered REST API using Docker.

It builds upon **Week 03 — LLM REST API**, which uses FastAPI and OpenRouter to generate AI responses.

The goal is to make the application portable and easier to run across different environments using Docker containers.

## Learning Objectives

- Understand Docker images and containers.
- Write a Dockerfile.
- Build a custom Docker image.
- Run a FastAPI application inside a Docker container.
- Configure environment variables securely.
- Map container ports to host ports.
- Inspect and manage Docker containers.
- View application logs.

## Project Architecture

```text
Client (Browser)
      |
      | HTTP Request
      v
Host Machine (Port 8001)
      |
      | Docker Port Mapping
      v
Docker Container (Port 8000)
      |
      v
FastAPI Application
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

## Tech Stack

- Python 3.12
- FastAPI
- Uvicorn
- HTTPX
- OpenRouter API
- Docker

## Project Structure

```text
week-04-ai-service-containerization/
│
├── src/
│   ├── main.py
│   ├── schemas/
│   └── services/
│
├── .env
├── .env.example
├── .gitignore
├── .dockerignore
├── Dockerfile
├── requirements.txt
└── README.md
```

## Environment Configuration

Create a `.env` file using `.env.example` as a reference.

```env
OPENROUTER_API_KEY=your_api_key_here
OPENROUTER_MODEL=your_model_name_here
```

Never commit your actual `.env` file or expose your API key.

## Docker Setup

### 1. Build the Docker Image

```bash
docker build -t ai-engineering-api:week4 .
```

### 2. Run the Container

```bash
docker run -d \
  --name ai-api-week4-container \
  -p 8001:8000 \
  --env-file .env \
  ai-engineering-api:week4
```

### 3. Verify the Container

```bash
docker ps
```

### 4. View Container Logs

```bash
docker logs ai-api-week4-container
```

### 5. Stop the Container

```bash
docker stop ai-api-week4-container
```

### 6. Start the Container Again

```bash
docker start ai-api-week4-container
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Checks API health |
| POST | `/api/chat` | Generates an AI response |

## API Documentation

FastAPI automatically provides interactive Swagger documentation.

Open:

http://localhost:8001/docs

### Example Chat Request

```json
{
  "message": "Explain Docker in simple words."
}
```

### Example Health Response

```json
{
  "status": "healthy",
  "message": "AI backend is running"
}
```

## Key Docker Concepts Learned

- **Image:** A packaged blueprint used to create containers.
- **Container:** A running instance of a Docker image.
- **Dockerfile:** Instructions for building an image.
- **Dockerignore:** Files excluded from the Docker build context.
- **Port Mapping:** Connects a host port to a container port.
- **Environment Variables:** Configure applications without hardcoding secrets.
- **Docker Logs:** Show application output and errors.

## What I Learned

I learned how to take an existing FastAPI application and package it into a Docker image.

I also practiced running containers, mapping ports, managing container lifecycles, and inspecting logs.

## Project Status

Week 04 — AI Service Containerization

**Status:** Implementation completed; final verification and documentation in progress.

Part of my 52-week journey toward becoming a Full-Stack AI Engineer.

GitHub: https://github.com/firaol20/ai-engineering-lab
