# face_recognition/celery.py
# import os
# from celery import Celery

# os.environ.setdefault("DJANGO_SETTINGS_MODULE", "face_recognition.settings")

# app = Celery("face_recognition")
# app.config_from_object("django.conf:settings", namespace="CELERY")
# app.autodiscover_tasks()

from celery import Celery

app = Celery("face_recognition")

app.conf.broker_url = "redis://127.0.0.1:6379/0"
app.conf.broker_connection_retry_on_startup = True
