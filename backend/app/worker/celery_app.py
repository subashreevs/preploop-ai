"""Celery app, activated starting Phase 5 for background Gmail/Calendar sync.

Phases 1-4 use FastAPI BackgroundTasks for the occasional async job (e.g.
embedding generation) instead of requiring a running worker for local/demo use.
"""
from celery import Celery

from app.config import get_settings

settings = get_settings()

celery_app = Celery("preploop", broker=settings.redis_url, backend=settings.redis_url)
celery_app.conf.task_serializer = "json"
celery_app.conf.result_serializer = "json"
celery_app.conf.accept_content = ["json"]
