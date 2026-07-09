"""
Celery app instance. Kept in its own module (not main.py) so it can be
imported both by the FastAPI process (to enqueue tasks) and by the worker
process (`celery -A app.workers.celery_app worker`) without importing FastAPI
itself into the worker process.
"""
from celery import Celery

from app.config.settings import settings

celery_app = Celery(
    "docusense",
    broker=settings.celery_broker,
    backend=settings.celery_backend,
    include=["app.workers.tasks_ocr", "app.workers.tasks_extraction", "app.workers.tasks_reports"],
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    # Acks-late + reject-on-worker-lost: if a worker crashes mid-OCR (e.g. OOM
    # on a large PDF), the task is requeued instead of silently vanishing —
    # important because a "lost" document with no error message is much
    # harder to debug than one that visibly retries and eventually fails.
    task_acks_late=True,
    worker_reject_on_worker_lost=True,
    task_track_started=True,
    task_time_limit=600,       # hard kill at 10 min
    task_soft_time_limit=540,  # allow cleanup before hard kill
    broker_connection_retry_on_startup=True,
)
