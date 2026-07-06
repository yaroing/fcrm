import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")

app = Celery("fcrm")
# Lit la config Celery depuis les settings Django (préfixe CELERY_)
app.config_from_object("django.conf:settings", namespace="CELERY")
# Découvre les tâches dans chaque app installée (apps/*/tasks.py)
app.autodiscover_tasks()


@app.task(bind=True, ignore_result=True)
def debug_ping(self):
    """Tâche de validation : prouve que le worker Celery répond."""
    return "pong"
