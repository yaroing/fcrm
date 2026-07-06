from django.conf import settings
from rest_framework import serializers

from apps.core.enums import FeedbackType, Language
from apps.programs.models import Location, Program

from .models import Feedback
from .services import create_feedback


class FeedbackCreateSerializer(serializers.Serializer):
    """
    Soumission d'un feedback (web public ou saisie agent).

    Le contexte fournit `organization`, `channel` et `created_by`.
    Règle : consentement obligatoire si des données personnelles sont fournies.
    """

    feedback_type = serializers.ChoiceField(
        choices=FeedbackType.choices, required=False, allow_blank=True
    )
    program = serializers.UUIDField(required=False, allow_null=True)
    location = serializers.UUIDField(required=False, allow_null=True)
    message = serializers.CharField(min_length=1, max_length=5000, trim_whitespace=True)
    language = serializers.ChoiceField(choices=Language.choices, default=Language.FR)

    is_anonymous = serializers.BooleanField(default=True)
    name = serializers.CharField(required=False, allow_blank=True, default="")
    phone = serializers.CharField(required=False, allow_blank=True, default="")
    email = serializers.EmailField(required=False, allow_blank=True, default="")
    consent_given = serializers.BooleanField(default=False)
    attachment = serializers.FileField(required=False, allow_null=True)

    def validate_attachment(self, value):
        if value is None:
            return None
        if value.size > settings.ATTACHMENT_MAX_SIZE:
            mo = settings.ATTACHMENT_MAX_SIZE // (1024 * 1024)
            raise serializers.ValidationError(f"Fichier trop volumineux (max {mo} Mo).")
        ctype = getattr(value, "content_type", "")
        if ctype and ctype not in settings.ATTACHMENT_ALLOWED_TYPES:
            raise serializers.ValidationError("Type de fichier non autorisé (image ou PDF).")
        return value

    # --- Validation ------------------------------------------------------
    def _org(self):
        return self.context["organization"]

    def validate_program(self, value):
        if value is None:
            return None
        if not Program.objects.filter(
            id=value, organization=self._org(), is_active=True
        ).exists():
            raise serializers.ValidationError("Programme inconnu ou inactif.")
        return value

    def validate_location(self, value):
        if value is None:
            return None
        if not Location.objects.filter(id=value, organization=self._org()).exists():
            raise serializers.ValidationError("Localisation inconnue.")
        return value

    def validate(self, attrs):
        anonymous = attrs.get("is_anonymous", True)
        name = (attrs.get("name") or "").strip()
        phone = (attrs.get("phone") or "").strip()
        email = (attrs.get("email") or "").strip()

        if anonymous:
            # Soumission anonyme : on n'enregistre aucune donnée d'identité.
            attrs["name"] = attrs["phone"] = attrs["email"] = ""
        else:
            has_personal = bool(name or phone or email)
            if has_personal and not attrs.get("consent_given"):
                raise serializers.ValidationError(
                    {"consent_given": "Le consentement est obligatoire si vous "
                                      "fournissez des données personnelles."}
                )
        return attrs

    # --- Création --------------------------------------------------------
    def create(self, validated):
        from django.utils import timezone

        org = self.context["organization"]
        program = (
            Program.objects.get(id=validated["program"])
            if validated.get("program")
            else None
        )
        location = (
            Location.objects.get(id=validated["location"])
            if validated.get("location")
            else None
        )
        anonymous = validated.get("is_anonymous", True)
        consent = bool(validated.get("consent_given")) and not anonymous

        submitter_data = {
            "is_anonymous": anonymous,
            "name": validated.get("name") or None,
            "phone": validated.get("phone") or None,
            "email": validated.get("email") or None,
            "consent_given": consent,
            "consent_date": timezone.now() if consent else None,
            "preferred_language": validated.get("language", Language.FR),
        }

        return create_feedback(
            organization=org,
            message=validated["message"],
            language=validated.get("language", Language.FR),
            channel=self.context["channel"],
            program=program,
            location=location,
            declared_type=validated.get("feedback_type") or None,
            submitter_data=submitter_data,
            created_by=self.context.get("created_by"),
            attachment=validated.get("attachment"),
        )


class FeedbackCreatedSerializer(serializers.Serializer):
    """Réponse renvoyée après une soumission réussie."""

    tracking_code = serializers.CharField()
    detail = serializers.CharField()


class ResponseInlineSerializer(serializers.Serializer):
    content = serializers.CharField()
    sent_at = serializers.DateTimeField(allow_null=True)


class FeedbackTrackSerializer(serializers.ModelSerializer):
    """Vue publique de suivi (via tracking code, sans login)."""

    program = serializers.CharField(source="program.name", default=None)
    response = serializers.SerializerMethodField()

    class Meta:
        model = Feedback
        fields = [
            "tracking_code",
            "feedback_type",
            "status",
            "program",
            "received_at",
            "updated_at",
            "response",
        ]

    def get_response(self, obj):
        resp = getattr(obj, "response", None)
        if resp is None:
            return None
        return ResponseInlineSerializer(resp).data
