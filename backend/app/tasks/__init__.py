from celery import Celery

from app.config import settings

celery_app = Celery(
    "mini_oj",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_routes={
        "app.tasks.judge_task.judge_submission": {"queue": "judge"},
    },
    task_soft_time_limit=240,
    task_time_limit=300,
    worker_prefetch_multiplier=1,
    task_acks_late=True,
)
