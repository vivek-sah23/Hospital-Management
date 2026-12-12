"""Celery app: async CSV export + scheduled reminders and monthly reports.

Run:  celery -A app.worker worker -l info
      celery -A app.worker beat -l info
"""
from celery import Celery
from celery.schedules import crontab

from app.core.config import settings
from app.services import jobs

broker = settings.redis_url or "redis://localhost:6379/0"
celery = Celery("hms", broker=broker, backend=broker)
celery.conf.update(timezone=settings.timezone, enable_utc=False, task_ignore_result=True)
celery.conf.beat_schedule = {
    "daily-reminders": {
        "task": "hms.daily_reminders",
        "schedule": crontab(hour=settings.reminder_hour, minute=0),
    },
    "monthly-reports": {
        "task": "hms.monthly_reports",
        "schedule": crontab(day_of_month=1, hour=7, minute=0),
    },
}


@celery.task(name="hms.export_csv")
def export_csv_task(job_id: int):
    jobs.build_export(job_id)


@celery.task(name="hms.daily_reminders")
def daily_reminders_task():
    return jobs.send_daily_reminders()


@celery.task(name="hms.monthly_reports")
def monthly_reports_task():
    return jobs.send_monthly_reports()
