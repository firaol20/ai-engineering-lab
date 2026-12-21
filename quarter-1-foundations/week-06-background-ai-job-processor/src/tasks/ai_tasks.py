import time

from src.core.celery_app import celery_app


@celery_app.task(
    bind=True,
    name="src.tasks.ai_tasks.process_ai_task",
    autoretry_for=(Exception,),
    retry_kwargs={"max_retries": 3},
    retry_backoff=True,
    retry_backoff_max=60,
    retry_jitter=True,
)
def process_ai_task(self, prompt: str) -> dict:
    """
    Simulate a slow AI task running in the background.
    Automatically retries when an unexpected error occurs.
    """

    self.update_state(
        state="PROGRESS",
        meta={"stage": "processing"},
    )

    time.sleep(5)

    return {
        "prompt": prompt,
        "response": f"Simulated AI response for: {prompt}",
        "status": "completed",
    }