from celery import Celery
from ..config import settings

celery_app = Celery(
    "ott_worker",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=["app.worker.tasks"],
)

# Optional: configure task modules
celery_app.autodiscover_tasks(["app"])

# A simple task to test
@celery_app.task(bind=True)
def debug_task(self):
    return f"Task request: {self.request!r}"
