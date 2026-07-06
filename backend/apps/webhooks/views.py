"""
Réception de SMS entrants.

V1 : module SIMULÉ. L'endpoint `/sms/simulate/` permet de tester le flux sans
passerelle réelle. L'endpoint `/webhooks/sms/` est prêt pour Twilio / Africa's
Talking : il accepte le format de leur webhook ; la validation de signature est
à activer en production (voir TODO).
"""
from drf_spectacular.utils import extend_schema
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.enums import Channel, Language, SentVia
from apps.core.tenancy import get_public_organization
from apps.feedbacks.services import create_feedback


class InboundSMSSerializer(serializers.Serializer):
    """Charge utile commune (simulateur + webhook normalisé)."""

    sender = serializers.CharField(max_length=64, help_text="Numéro de l'expéditeur")
    body = serializers.CharField(max_length=5000, help_text="Texte du SMS")
    language = serializers.ChoiceField(
        choices=Language.choices, default=Language.FR, required=False
    )


def _create_sms_feedback(org, sender, body, language):
    """Crée un feedback depuis un SMS entrant (type auto-classifié)."""
    feedback = create_feedback(
        organization=org,
        message=body,
        language=language,
        channel=Channel.SMS,
        declared_type=None,  # pas de type déclaré -> classification automatique
        submitter_data={
            "is_anonymous": False,
            "phone": sender,
            "consent_given": False,
            "preferred_channel": SentVia.SMS,
            "preferred_language": language,
        },
    )
    return feedback


class SMSSimulateView(APIView):
    """Simule la réception d'un SMS entrant (tests / démo sans passerelle)."""

    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(request=InboundSMSSerializer, summary="Simuler un SMS entrant")
    def post(self, request):
        org = get_public_organization(request)
        serializer = InboundSMSSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        d = serializer.validated_data
        feedback = _create_sms_feedback(org, d["sender"], d["body"], d["language"])
        return Response(
            {"tracking_code": feedback.tracking_code, "detail": "SMS reçu (simulé)."},
            status=status.HTTP_201_CREATED,
        )


class TwilioSMSWebhookView(APIView):
    """
    Webhook SMS entrant (format Twilio : champs `From`, `Body`).
    Prêt pour la production ; activer la validation de signature avant déploiement.
    """

    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(summary="Webhook SMS entrant (Twilio/Africa's Talking)")
    def post(self, request):
        # TODO production : valider la signature (X-Twilio-Signature) et rejeter
        # toute requête non signée avant tout traitement.
        org = get_public_organization(request)
        sender = request.data.get("From") or request.data.get("sender")
        body = request.data.get("Body") or request.data.get("body")
        if not sender or not body:
            return Response(
                {"detail": "Champs From/Body requis."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        feedback = _create_sms_feedback(org, sender, body, Language.FR)
        # Twilio attend une réponse rapide (TwiML/200).
        return Response(
            {"tracking_code": feedback.tracking_code}, status=status.HTTP_200_OK
        )
