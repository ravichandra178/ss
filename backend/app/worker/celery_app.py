from celery import Celery
from .config import settings  # we will add a config later

celery_app = Celery(
    "ott_worker",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
)

# Optional: configure task modules
celery_app.autodiscover_tasks(["app"])
