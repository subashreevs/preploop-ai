"""Background sync tasks. Wired up to real Gmail/Calendar APIs in Phase 5."""
from app.worker.celery_app import celery_app


@celery_app.task
def sync_gmail_task(user_id: str) -> str:
    raise NotImplementedError("Live Gmail sync task lands in Phase 5")


@celery_app.task
def sync_calendar_task(user_id: str) -> str:
    raise NotImplementedError("Live Calendar sync task lands in Phase 5")
