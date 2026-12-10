import os
from celery import Celery
from celery.schedules import crontab
from app import create_app

flask_app = create_app()

celery = Celery(
    "exam_portal",
    broker=os.getenv("REDIS_URL", "redis://localhost:6379/0"),
    backend=os.getenv("REDIS_URL", "redis://localhost:6379/0"),
    include=["tasks"],
)

celery.conf.timezone = "Asia/Kolkata"

# Scheduled periodic jobs (Celery Beat)
celery.conf.beat_schedule = {
    "daily-exam-reminders": {
        "task": "tasks.send_daily_exam_reminders",
        "schedule": crontab(hour=8, minute=0),
    },
    "monthly-admin-report": {
        "task": "tasks.generate_monthly_report",
        "schedule": crontab(day_of_month=1, hour=9, minute=0),
    },
}


class ContextTask(celery.Task):
    def __call__(self, *args, **kwargs):
        with flask_app.app_context():
            return self.run(*args, **kwargs)


celery.Task = ContextTask
