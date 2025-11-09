from __future__ import annotations

from celery import Celery

from app.core.config import settings
from app.core.logging import configure_logging

celery_app = Celery("vortex", broker=settings.celery_broker_url, backend=settings.celery_result_backend)
configure_logging()


@celery_app.task
def monitor_disputes() -> str:
    return "ok"
