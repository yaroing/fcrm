"""
Opérations de traitement d'un cas (source de vérité unique).

Toutes les mutations d'état passent par ici afin de garantir :
  - le respect de la machine à états (transitions autorisées) ;
  - la création systématique d'une entrée d'audit (CaseAction) ;
  - la règle critique : aucune CLOTURE sans réponse enregistrée.
"""
from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from apps.core.enums import ActionType, SentVia, Status
from apps.notifications.services import create_notification

from .models import CaseAction, Referral, Response
from .state_machine import can_transition

# Message de clôture neutre imposé pour les cas sensibles (PSEA).
PSEA_CLOSURE_MESSAGE = (
    "Votre signalement a été reçu et traité conformément à nos procédures."
)


def _log(feedback, actor, action_type, *, old="", new="", description=""):
    return CaseAction.objects.create(
        feedback=feedback,
        actor=actor,
        action_type=action_type,
        old_status=old,
        new_status=new,
        description=description,
    )


@transaction.atomic
def change_status(feedback, target_status, actor, *, note=""):
    """Applique une transition de statut validée par la machine à états."""
    current = feedback.status
    if target_status == current:
        raise ValidationError({"status": "Le cas est déjà dans ce statut."})
    if not can_transition(current, target_status):
        raise ValidationError(
            {"status": f"Transition non autorisée : {current} → {target_status}."}
        )
    feedback.status = target_status
    if target_status == Status.CLOTURE:
        feedback.closed_at = timezone.now()
    feedback.save(update_fields=["status", "closed_at", "updated_at"])
    _log(
        feedback, actor, ActionType.STATUS_CHANGE,
        old=current, new=target_status, description=note,
    )
    return feedback


@transaction.atomic
def assign(feedback, assignee, actor):
    """Assigne le cas à un utilisateur et passe en ASSIGNE si pertinent."""
    feedback.assigned_to = assignee
    old = feedback.status
    if old in (Status.RECU, Status.EN_ANALYSE):
        feedback.status = Status.ASSIGNE
    feedback.save(update_fields=["assigned_to", "status", "updated_at"])
    _log(
        feedback, actor, ActionType.ASSIGNMENT,
        old=old, new=feedback.status,
        description=f"Assigné à {assignee.username}.",
    )
    return feedback


@transaction.atomic
def add_response(feedback, content, actor, sent_via=SentVia.DISPLAY):
    """Crée/met à jour la réponse de clôture (sans clôturer)."""
    if not content or not content.strip():
        raise ValidationError({"content": "La réponse ne peut pas être vide."})
    response, _created = Response.objects.update_or_create(
        feedback=feedback,
        defaults={"content": content.strip(), "sent_via": sent_via, "created_by": actor},
    )
    _log(feedback, actor, ActionType.RESPONSE, description="Réponse enregistrée.")
    return response


@transaction.atomic
def close_case(feedback, response_content, actor, *, neutral=False, force=False):
    """
    Clôture un cas. RÈGLE CRITIQUE : une réponse est obligatoire.
    `neutral=True` impose le message de clôture PSEA (sans détail du traitement).
    `force=True` (PSEA) autorise la clôture directe sans passer par TRAITE.
    """
    if feedback.status == Status.CLOTURE:
        raise ValidationError({"status": "Le cas est déjà clôturé."})
    if not force and not can_transition(feedback.status, Status.CLOTURE):
        raise ValidationError(
            {"status": "Le cas doit être au statut TRAITE avant la clôture."}
        )

    content = PSEA_CLOSURE_MESSAGE if neutral else (response_content or "").strip()
    if not content:
        raise ValidationError(
            {"response_content": "Une réponse de clôture est obligatoire."}
        )

    # Détermine le canal d'envoi à partir du contact de l'auteur.
    submitter = feedback.submitter
    if submitter.phone:
        sent_via = SentVia.SMS
    elif submitter.email:
        sent_via = SentVia.EMAIL
    else:
        sent_via = SentVia.DISPLAY

    Response.objects.update_or_create(
        feedback=feedback,
        defaults={"content": content, "sent_via": sent_via, "created_by": actor,
                  "sent_at": timezone.now()},
    )

    old_status = feedback.status
    feedback.status = Status.CLOTURE
    feedback.closed_at = timezone.now()
    feedback.save(update_fields=["status", "closed_at", "updated_at"])

    _log(
        feedback, actor, ActionType.STATUS_CHANGE,
        old=old_status, new=Status.CLOTURE,
        description="Clôture avec réponse.",
    )

    # Notification à l'auteur si un contact est disponible.
    # PSEA : on n'envoie que le message neutre (jamais le contenu du traitement).
    if sent_via in (SentVia.SMS, SentVia.EMAIL):
        recipient = submitter.phone if sent_via == SentVia.SMS else submitter.email
        create_notification(
            feedback=feedback,
            recipient=recipient,
            channel=sent_via,
            content=content,
        )
    return feedback


@transaction.atomic
def add_referral(feedback, *, service_name, contact, notes, consent_documented, actor):
    """Crée un référencement vers un service externe + entrée d'audit."""
    if not service_name or not service_name.strip():
        raise ValidationError({"service_name": "Le service de référencement est requis."})
    referral = Referral.objects.create(
        feedback=feedback,
        service_name=service_name.strip(),
        contact=(contact or "").strip() or None,
        notes=(notes or "").strip(),
        consent_documented=bool(consent_documented),
        referred_by=actor,
    )
    _log(
        feedback, actor, ActionType.REFERENCE,
        description=f"Référé vers : {referral.service_name}.",
    )
    return referral


@transaction.atomic
def reopen_case(feedback, actor, *, note=""):
    """Réouvre un cas clôturé (superviseur/admin)."""
    if feedback.status != Status.CLOTURE:
        raise ValidationError({"status": "Seul un cas clôturé peut être rouvert."})
    old = feedback.status
    feedback.status = Status.ROUVERT
    feedback.closed_at = None
    feedback.save(update_fields=["status", "closed_at", "updated_at"])
    _log(
        feedback, actor, ActionType.REOPEN,
        old=old, new=Status.ROUVERT, description=note or "Cas rouvert.",
    )
    return feedback
