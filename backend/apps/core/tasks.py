"""
Tâches système planifiées (Celery beat).

- check_sla_overdue : alerte les responsables des cas ayant dépassé leur SLA.
- purge_expired_data : supprime les données au-delà de la durée de conservation.

Programmation : voir CELERY_BEAT_SCHEDULE dans config/settings/base.py.
"""
import logging
from datetime import timedelta

from celery import shared_task
from django.conf import settings
from django.utils import timezone

logger = logging.getLogger("fcrm.audit")


@shared_task
def check_sla_overdue():
    """
    Repère les cas non clôturés dont l'échéance SLA est dépassée et n'ayant pas
    encore été signalés, puis notifie les responsables (message NEUTRE : pas de
    contenu de plainte). Les cas sensibles alertent les points focaux PSEA.
    """
    from apps.accounts.models import User
    from apps.core.enums import Role, SentVia, Status
    from apps.feedbacks.models import Feedback
    from apps.notifications.services import create_notification

    now = timezone.now()
    overdue = (
        Feedback.objects.filter(due_at__lt=now, sla_alerted=False, closed_at__isnull=True)
        .exclude(status=Status.CLOTURE)
        .select_related("organization")
    )

    alerted = 0
    for fb in overdue:
        if fb.is_sensitive:
            roles = [Role.PSEA_FOCAL_POINT]
        else:
            roles = [Role.SUPERVISEUR, Role.ADMIN]
        recipients = User.objects.filter(
            organization=fb.organization, role__in=roles, is_active=True
        ).exclude(email="")
        content = (
            f"Le cas {fb.tracking_code} a dépassé son délai de traitement "
            f"(échéance : {fb.due_at:%Y-%m-%d %H:%M}). Merci de le prendre en charge."
        )
        for user in recipients:
            create_notification(
                feedback=fb, recipient=user.email, channel=SentVia.EMAIL, content=content
            )
        fb.sla_alerted = True
        fb.save(update_fields=["sla_alerted"])
        alerted += 1

    logger.info("check_sla_overdue: %s cas en retard signalés", alerted)
    return alerted


@shared_task
def purge_expired_data():
    """
    Supprime les feedbacks (et données liées en cascade : Submitter, audit,
    réponses, notifications…) dont la réception dépasse la durée de conservation
    configurée (DATA_RETENTION_MONTHS). Conformité RGPD (minimisation/finalité).
    """
    from apps.feedbacks.models import Feedback

    months = settings.DATA_RETENTION_MONTHS
    cutoff = timezone.now() - timedelta(days=30 * months)
    qs = Feedback.objects.filter(received_at__lt=cutoff)
    count = qs.count()
    qs.delete()
    logger.info("purge_expired_data: %s feedbacks expirés supprimés (> %s mois)", count, months)
    return count
