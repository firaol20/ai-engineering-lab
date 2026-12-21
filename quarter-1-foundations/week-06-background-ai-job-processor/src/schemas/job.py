from pydantic import BaseModel, Field


class JobCreate(BaseModel):
    prompt: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="The prompt to process",
    )


class JobCreated(BaseModel):
    job_id: str
    status: str
    message: str


class JobStatus(BaseModel):
    job_id: str
    status: str


class JobResult(BaseModel):
    job_id: str
    status: str
    result: dict | None = None
    error: str | None = None