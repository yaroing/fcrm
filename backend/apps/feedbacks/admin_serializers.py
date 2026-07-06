from django.utils import timezone
from rest_framework import serializers

from apps.core.enums import Role, Status

from .models import Attachment, CaseAction, Feedback, Referral, Response


def sla_state(feedback) -> str:
    """État SLA : closed / overdue / on_time (pour les badges et KPI)."""
    if feedback.status in (Status.CLOTURE,):
        return "closed"
    if feedback.due_at and timezone.now() > feedback.due_at:
        return "overdue"
    return "on_time"


class CaseActionSerializer(serializers.ModelSerializer):
    actor = serializers.CharField(source="actor.username", default=None)

    class Meta:
        model = CaseAction
        fields = [
            "id", "action_type", "actor", "old_status", "new_status",
            "description", "created_at",
        ]


class ResponseSerializer(serializers.ModelSerializer):
    created_by = serializers.CharField(source="created_by.username", default=None)

    class Meta:
        model = Response
        fields = ["id", "content", "sent_via", "delivery_status", "sent_at", "created_by"]


class ReferralSerializer(serializers.ModelSerializer):
    referred_by = serializers.CharField(source="referred_by.username", default=None)

    class Meta:
        model = Referral
        fields = [
            "id", "service_name", "contact", "notes",
            "consent_documented", "referred_by", "created_at",
        ]


class AttachmentSerializer(serializers.ModelSerializer):
    # On n'expose PAS l'URL du fichier : le téléchargement passe par un endpoint
    # contrôlé (RBAC + isolation PSEA), jamais par une URL média publique.
    class Meta:
        model = Attachment
        fields = ["id", "filename", "content_type", "size", "created_at"]


class ReferInputSerializer(serializers.Serializer):
    service_name = serializers.CharField()
    contact = serializers.CharField(required=False, allow_blank=True)
    notes = serializers.CharField(required=False, allow_blank=True)
    consent_documented = serializers.BooleanField(default=False)


def _submitter_payload(sub, context):
    """
    Données de l'auteur. Les coordonnées (nom/téléphone/email) ne sont révélées
    qu'aux rôles ADMIN et SUPERVISEUR ; un GESTIONNAIRE ne voit que des méta-infos.
    """
    user = context["request"].user
    # Le point focal PSEA voit les coordonnées (référencement du survivant).
    can_see = user.role in (Role.ADMIN, Role.SUPERVISEUR, Role.PSEA_FOCAL_POINT)
    return {
        "is_anonymous": sub.is_anonymous,
        "consent_given": sub.consent_given,
        "preferred_language": sub.preferred_language,
        "has_contact": sub.has_contact,
        "name": sub.name if can_see else None,
        "phone": sub.phone if can_see else None,
        "email": sub.email if can_see else None,
    }


class FeedbackListSerializer(serializers.ModelSerializer):
    program = serializers.CharField(source="program.name", default=None)
    location = serializers.CharField(source="location.name", default=None)
    assigned_to = serializers.CharField(source="assigned_to.username", default=None)
    sla_state = serializers.SerializerMethodField()

    class Meta:
        model = Feedback
        fields = [
            "id", "tracking_code", "feedback_type", "status", "priority",
            "program", "location", "assigned_to", "sla_state",
            "received_at", "due_at", "closed_at",
        ]

    def get_sla_state(self, obj):
        return sla_state(obj)


class FeedbackDetailSerializer(serializers.ModelSerializer):
    program = serializers.CharField(source="program.name", default=None)
    location = serializers.CharField(source="location.name", default=None)
    assigned_to = serializers.CharField(source="assigned_to.username", default=None)
    created_by = serializers.CharField(source="created_by.username", default=None)
    sla_state = serializers.SerializerMethodField()
    submitter = serializers.SerializerMethodField()
    response = serializers.SerializerMethodField()
    actions = CaseActionSerializer(many=True, read_only=True)
    referrals = ReferralSerializer(many=True, read_only=True)
    attachments = AttachmentSerializer(many=True, read_only=True)

    class Meta:
        model = Feedback
        fields = [
            "id", "tracking_code", "channel", "feedback_type", "category",
            "program", "location", "message", "language", "status", "priority",
            "is_sensitive", "sensitive_reason", "assigned_to", "created_by",
            "sla_state", "received_at", "due_at", "closed_at",
            "submitter", "response", "actions", "referrals", "attachments",
        ]

    def get_sla_state(self, obj):
        return sla_state(obj)

    def get_submitter(self, obj):
        sub = getattr(obj, "submitter", None)
        if sub is None:
            return None
        return _submitter_payload(sub, self.context)

    def get_response(self, obj):
        resp = getattr(obj, "response", None)
        return ResponseSerializer(resp).data if resp else None


# --- Entrées des actions ---------------------------------------------------
class TransitionInputSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=Status.choices)
    note = serializers.CharField(required=False, allow_blank=True)


class AssignInputSerializer(serializers.Serializer):
    user_id = serializers.UUIDField()


class RespondInputSerializer(serializers.Serializer):
    content = serializers.CharField()


class CloseInputSerializer(serializers.Serializer):
    response_content = serializers.CharField()


class ReopenInputSerializer(serializers.Serializer):
    note = serializers.CharField(required=False, allow_blank=True)


class PatchFeedbackSerializer(serializers.ModelSerializer):
    """Mise à jour partielle limitée (catégorie/type) — hors statut/assignation."""

    class Meta:
        model = Feedback
        fields = ["feedback_type", "category", "priority"]
