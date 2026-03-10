from celery import Celery
from config import settings

celery_app = Celery(
    "dermametrics_tasks",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["backend.tasks"]
)

celery_app.conf.update(
    # task settings
    task_track_started=True,
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",

    # time settings
    timezone="UTC",
    enable_utc=True,

    # worker settings
    worker_concurrency=4,
    worker_prefetch_multiplier=1,
    task_acks_late=True,
    task_reject_on_worker_lost=True,
)