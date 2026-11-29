from fastapi import FastAPI
from src.schemas.chat import ChatRequest
from src.services.llm_service import generate_response

app = FastAPI(
    title="AI Engineering API",
    description="My Week 3 AI Engineering REST API",
    version="1.0.0"
)


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "message": "AI backend is running"
    }


@app.post("/api/chat")
def chat(request: ChatRequest):
    ai_response = generate_response(request.message)

    return {
        "response": ai_response
    }