"""Scheduled analytics warehouse refresh task."""

from celery_app import celery_app
from src.etl.analytics_batch import run_analytics_batch


@celery_app.task(name="run_analytics_etl_batch", bind=True, max_retries=3)
def run_analytics_etl_batch(self, batch_id: str | None = None) -> dict[str, object]:
    """Run an atomic analytics batch; Celery retries use a stable batch UUID."""
    selected_id = batch_id or self.request.id
    try:
        return run_analytics_batch(batch_id=selected_id)
    except Exception as error:
        raise self.retry(exc=error, countdown=60)
