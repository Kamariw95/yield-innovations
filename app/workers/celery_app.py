from celery import Celery

from app.config import settings

celery_app = Celery(
    "yield_innovations",
    broker=settings.redis_url or "redis://localhost:6379/0",
    backend=settings.redis_url or "redis://localhost:6379/0",
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_routes={
        "app.workers.tasks.recommendation.*": {"queue": "recommendations"},
    },
)

celery_app.autodiscover_tasks(["app.workers.tasks"])
