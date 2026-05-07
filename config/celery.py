"""
Celery configuration for CDP background tasks.
"""
import os
from celery import Celery, shared_task
from utils.logger import log_info
from middleware.request_id import request_id_var

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

app = Celery('cdp')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()


@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')

@shared_task
def sync_task(data, request_id=None):
    request_id_var.set(request_id)

    log_info(
        "Segment refresh started",
        segment_id="seg_xyz"
    )