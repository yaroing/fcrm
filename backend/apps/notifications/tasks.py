"""
Tâches Celery d'envoi de notifications.

Deux modes (réglage NOTIFICATIONS_MODE) :
  - SIMULATED (défaut V1) : la notification est enregistrée avec le statut
    SIMULATED, sans envoi réel ;
  - REAL : envoi effectif. Les emails partent via le backend email Django
    (SMTP en production, console en développement). Les SMS réels nécessitent
    une passerelle (Twilio) non incluse en V1 — ils sont marqués FAILED.

RÈGLE PSEA : `content` ne doit jamais contenir le contenu d'une plainte sensible.
"""
import logging

from celery import shared_task
from django.conf import settings
from django.utils import timezone

logger = logging.getLogger("fcrm.audit")


@shared_task
def send_notification(notification_id):
    """Envoie (ou simule) une notification déjà créée en base."""
    from apps.core.enums import DeliveryStatus

    from .models import Notification

    try:
        notif = Notification.objects.get(pk=notification_id)
    except Notification.DoesNotExist:
        logger.warning("Notification %s introuvable", notification_id)
        return

    if settings.NOTIFICATIONS_MODE != "REAL":
        notif.status = DeliveryStatus.SIMULATED
        notif.sent_at = timezone.now()
        notif.save(update_fields=["status", "sent_at"])
        logger.info("[SIMULATED] %s -> %s", notif.channel, notif.recipient)
        return

    try:
        _dispatch(notif)
    except Exception as exc:  # pragma: no cover - dépend de l'infra email
        notif.status = DeliveryStatus.FAILED
        notif.save(update_fields=["status"])
        logger.warning("Échec d'envoi de la notification %s : %s", notif.id, exc)


def _dispatch(notif):
    """Envoi réel. Email via le backend Django ; SMS non géré en V1."""
    from django.core.mail import EmailMessage

    from apps.core.enums import DeliveryStatus, SentVia

    if notif.channel == SentVia.EMAIL and notif.recipient:
        EmailMessage(
            subject=settings.NOTIFICATION_EMAIL_SUBJECT,
            body=notif.content,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[notif.recipient],
        ).send(fail_silently=False)
        notif.status = DeliveryStatus.SENT
        notif.sent_at = timezone.now()
        notif.save(update_fields=["status", "sent_at"])
        logger.info("[EMAIL] envoyé -> %s", notif.recipient)
    else:
        # Canal SMS en mode réel : passerelle non configurée en V1.
        notif.status = DeliveryStatus.FAILED
        notif.save(update_fields=["status"])
        logger.warning("Canal %s non pris en charge en envoi réel (V1).", notif.channel)
