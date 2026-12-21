from fastapi import APIRouter
from celery.result import AsyncResult

from src.core.celery_app import celery_app
from src.tasks.ai_tasks import process_ai_task
from src.schemas.job import (
    JobCreate,
    JobCreated,
    JobStatus,
    JobResult,
)

router = APIRouter(
    prefix="/api/jobs",
    tags=["Background Jobs"],
)


@router.post("", response_model=JobCreated, status_code=202)
def create_job(payload: JobCreate):
    """Submit a new background AI task."""

    task = process_ai_task.delay(payload.prompt)

    return JobCreated(
        job_id=task.id,
        status="PENDING",
        message="Your AI job has been submitted.",
    )


@router.get("/{job_id}", response_model=JobStatus)
def get_job_status(job_id: str):
    """Check the current status of a background job."""

    task = AsyncResult(job_id, app=celery_app)

    return JobStatus(
        job_id=job_id,
        status=task.state,
    )


@router.get("/{job_id}/result", response_model=JobResult)
def get_job_result(job_id: str):
    """Retrieve the result or error of a background job."""

    task = AsyncResult(job_id, app=celery_app)

    result = None
    error = None

    if task.state == "SUCCESS":
        result = task.result

    elif task.state == "FAILURE":
        error = str(task.result)

    return JobResult(
        job_id=job_id,
        status=task.state,
        result=result,
        error=error,
    )