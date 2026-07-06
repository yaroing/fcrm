from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.generics import RetrieveAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response as DRFResponse
from rest_framework.views import APIView

from apps.core.enums import Channel
from apps.core.permissions import CanSubmitFieldFeedback
from apps.core.tenancy import get_public_organization

from .models import Feedback
from .serializers import (
    FeedbackCreatedSerializer,
    FeedbackCreateSerializer,
    FeedbackTrackSerializer,
)


class PublicFeedbackSubmitView(APIView):
    """Soumission publique d'un feedback (formulaire web), sans authentification."""

    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        request=FeedbackCreateSerializer,
        responses={201: FeedbackCreatedSerializer},
        summary="Soumettre un feedback (public)",
    )
    def post(self, request):
        org = get_public_organization(request)
        serializer = FeedbackCreateSerializer(
            data=request.data,
            context={"organization": org, "channel": Channel.WEB, "created_by": None},
        )
        serializer.is_valid(raise_exception=True)
        feedback = serializer.save()
        return DRFResponse(
            {"tracking_code": feedback.tracking_code, "detail": "Feedback reçu."},
            status=status.HTTP_201_CREATED,
        )


class AgentFeedbackSubmitView(APIView):
    """Saisie d'un feedback par un agent terrain (authentifié)."""

    permission_classes = [CanSubmitFieldFeedback]

    @extend_schema(
        request=FeedbackCreateSerializer,
        responses={201: FeedbackCreatedSerializer},
        summary="Saisir un feedback (agent terrain)",
    )
    def post(self, request):
        serializer = FeedbackCreateSerializer(
            data=request.data,
            context={
                "organization": request.user.organization,
                "channel": Channel.AGENT,
                "created_by": request.user,
            },
        )
        serializer.is_valid(raise_exception=True)
        feedback = serializer.save()
        return DRFResponse(
            {"tracking_code": feedback.tracking_code, "detail": "Feedback enregistré."},
            status=status.HTTP_201_CREATED,
        )


class FeedbackTrackView(RetrieveAPIView):
    """Suivi public d'un feedback via son code de suivi (sans login)."""

    permission_classes = [AllowAny]
    authentication_classes = []
    serializer_class = FeedbackTrackSerializer
    lookup_field = "tracking_code"

    @extend_schema(summary="Suivre un feedback (public)")
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    def get_queryset(self):
        org = get_public_organization(self.request)
        return Feedback.objects.filter(organization=org).select_related("program")
