import asyncio
from datetime import datetime, timezone

from app.tasks import celery_app


@celery_app.task(name="app.tasks.judge_task.judge_submission", bind=True, max_retries=2)
def judge_submission(self, submission_id: str):
    """Main judging task. Will be fully implemented in Phase 2."""
    # Placeholder - will be implemented with Docker sandbox in Phase 2
    pass
