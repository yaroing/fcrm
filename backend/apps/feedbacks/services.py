"""
Logique métier de création d'un feedback (commune au web, à l'agent et au SMS).

Étapes : classification → calcul du SLA (due_at) → création Feedback + Submitter
→ audit trail (CaseAction) → accusé de réception (notification simulée) →
alerte PSEA neutre si le cas est sensible.
"""
from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from apps.classification.engine import classify
from apps.core.enums import (
    ActionType,
    DeliveryStatus,
    Priority,
    SentVia,
    Status,
)
from apps.notifications.services import create_notification
from apps.programs.models import SLAConfig

from .models import Attachment, CaseAction, Feedback, Submitter
from .utils import generate_tracking_code

# Message d'accusé de réception (neutre, valable y compris pour les cas sensibles).
ACK_TEMPLATE = (
    "Merci. Votre message (réf. {code}) a été reçu. "
    "Nous vous répondrons dans les meilleurs délais."
)
# Alerte PSEA : JAMAIS de contenu de plainte.
PSEA_ALERT = (
    "Un nouveau cas sensible a été reçu. Connectez-vous au module PSEA pour y accéder."
)


def _unique_tracking_code() -> str:
    for _ in range(10):
        code = generate_tracking_code()
        if not Feedback.objects.filter(tracking_code=code).exists():
            return code
    # Extrêmement improbable ; on laisse la contrainte d'unicité trancher.
    return generate_tracking_code()


def compute_due_at(organization, feedback_type, priority, program, received_at):
    """Calcule l'échéance SLA à partir de la config, avec repli sur le programme."""
    sla = (
        SLAConfig.objects.filter(
            organization=organization,
            feedback_type=feedback_type,
            priority=priority,
            is_active=True,
        )
        .order_by("hours")
        .first()
    )
    if sla:
        hours = sla.hours
    elif priority == Priority.CRITICAL:
        hours = program.sla_urgent_hours if program else 24
    else:
        hours = program.sla_standard_hours if program else 72
    return received_at + timedelta(hours=hours)


@transaction.atomic
def create_feedback(
    *,
    organization,
    message,
    language,
    channel,
    program=None,
    location=None,
    declared_type=None,
    submitter_data=None,
    created_by=None,
    attachment=None,
):
    """Crée un feedback complet et renvoie l'instance Feedback."""
    submitter_data = submitter_data or {}

    # 1. Classification (type + sensibilité)
    result = classify(message, organization, language, declared_type)
    feedback_type = result["feedback_type"]
    is_sensitive = result["is_sensitive"]
    priority = Priority.CRITICAL if is_sensitive else Priority.NORMAL

    received_at = timezone.now()
    due_at = compute_due_at(organization, feedback_type, priority, program, received_at)

    # 2. Feedback
    feedback = Feedback.objects.create(
        organization=organization,
        tracking_code=_unique_tracking_code(),
        channel=channel,
        feedback_type=feedback_type,
        program=program,
        location=location,
        message=message,
        language=language,
        status=Status.RECU,
        priority=priority,
        is_sensitive=is_sensitive,
        sensitive_reason=result["sensitive_reason"],
        created_by=created_by,
        due_at=due_at,
    )

    # 3. Submitter (données d'identité découplées + chiffrées)
    Submitter.objects.create(feedback=feedback, **submitter_data)

    # 3bis. Pièce jointe éventuelle
    if attachment is not None:
        Attachment.objects.create(
            feedback=feedback,
            file=attachment,
            filename=getattr(attachment, "name", "fichier"),
            content_type=getattr(attachment, "content_type", "") or "",
            size=getattr(attachment, "size", 0) or 0,
        )

    # 4. Audit trail
    CaseAction.objects.create(
        feedback=feedback,
        actor=created_by,
        action_type=ActionType.CREATION,
        new_status=Status.RECU,
        description=f"Feedback reçu via {channel}.",
    )
    CaseAction.objects.create(
        feedback=feedback,
        actor=created_by,
        action_type=ActionType.CLASSIFICATION,
        description=(
            f"Classé {feedback_type}"
            + (f" — SENSIBLE ({result['sensitive_reason']})" if is_sensitive else "")
        ),
    )

    # 5. Accusé de réception (si un contact est disponible)
    _send_acknowledgement(feedback)

    # 6. Alerte PSEA neutre si sensible
    if is_sensitive:
        _alert_psea(feedback)

    return feedback


def _send_acknowledgement(feedback):
    submitter = feedback.submitter
    if submitter.phone:
        recipient, channel = submitter.phone, SentVia.SMS
    elif submitter.email:
        recipient, channel = submitter.email, SentVia.EMAIL
    else:
        return  # anonyme / pas de contact : accusé affiché à l'écran uniquement
    create_notification(
        feedback=feedback,
        recipient=recipient,
        channel=channel,
        content=ACK_TEMPLATE.format(code=feedback.tracking_code),
    )


def _alert_psea(feedback):
    """Notifie les points focaux PSEA — message NEUTRE, sans contenu de plainte."""
    from apps.accounts.models import User
    from apps.core.enums import Role

    focal_points = User.objects.filter(
        organization=feedback.organization,
        role=Role.PSEA_FOCAL_POINT,
        is_active=True,
    ).exclude(email="")
    for fp in focal_points:
        create_notification(
            feedback=feedback,
            recipient=fp.email,
            channel=SentVia.EMAIL,
            content=PSEA_ALERT,
        )
