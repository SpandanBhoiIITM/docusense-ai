import logging

from app.workers.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(name="tasks.generate_daily_report")
def generate_daily_report_task() -> None:
    """
    Scheduled via Celery Beat (see README deployment section for the beat
    schedule config). Full implementation — querying documents processed in
    the last 24h and rendering PDF/Excel — lands in Phase 2C alongside the
    Reports REST endpoints, since both consume the same aggregation query and
    should share one function rather than duplicating it.
    """
    logger.info("daily_report.not_yet_implemented")
