"""Celery application entrypoint.

Run worker:  celery -A config worker -l info
Run beat:    celery -A config beat -l info --scheduler django_celery_beat.schedulers:DatabaseScheduler
"""
from __future__ import annotations

import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")

app = Celery("fsm")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()


@app.task(bind=True)
def debug_task(self) -> None:
    print(f"Request: {self.request!r}")
