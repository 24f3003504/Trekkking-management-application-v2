from celery import Celery
from celery.schedules import crontab
from flask import Flask

from config import Config
from models import db


flask_app = Flask(__name__)
flask_app.config.from_object(Config)
db.init_app(flask_app)

celery = Celery(
    flask_app.import_name,
    broker=flask_app.config["CELERY_BROKER_URL"],
    backend=flask_app.config["CELERY_RESULT_BACKEND"],
    include=["tasks"],
)
# celery.conf.update(flask_app.config)


class ContextTask(celery.Task):
    def __call__(self, *args, **kwargs):
        with flask_app.app_context():
            return self.run(*args, **kwargs)


celery.Task = ContextTask

# Celery Beat schedule — these two jobs run on a timer, no user triggers them.
celery.conf.beat_schedule = {
    "daily-trek-reminders": {
        "task": "tasks.send_daily_reminders",
        "schedule": crontab(hour=8, minute=0),  # every day at 8:00 AM
    },
    "monthly-activity-report": {
        "task": "tasks.generate_monthly_report",
        "schedule": crontab(day_of_month=1, hour=0, minute=5),  # 1st of month, 00:05
    },
}
celery.conf.timezone = "Asia/Kolkata"