import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

app = Celery('config')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

app.conf.beat_schedule = {
    'cek-jadwal-perawatan-harian': {
        'task': 'reminders.tasks.check_due_reminders',
        'schedule': crontab(hour=7, minute=0),
    },
}
