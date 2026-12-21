from fastapi import FastAPI

from src.api.jobs import router as jobs_router

app = FastAPI(
    title="AI Background Job Processor",
    description="An API for submitting and tracking background AI jobs.",
    version="1.0.0",
)


@app.get("/")
def root():
    return {
        "message": "AI Background Job Processor is running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


app.include_router(jobs_router)