from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny

from apps.core.permissions import IsAuthenticatedActive
from apps.core.tenancy import get_public_organization

from .models import Location, Program, ResponseTemplate
from .serializers import (
    PublicLocationSerializer,
    PublicProgramSerializer,
    ResponseTemplateSerializer,
)


class PublicProgramListView(ListAPIView):
    """Programmes actifs de l'organisation (pour le formulaire public)."""

    permission_classes = [AllowAny]
    authentication_classes = []
    serializer_class = PublicProgramSerializer
    pagination_class = None  # liste courte, pas de pagination

    def get_queryset(self):
        org = get_public_organization(self.request)
        return Program.objects.filter(organization=org, is_active=True)


class PublicLocationListView(ListAPIView):
    """Localisations actives de l'organisation (champ optionnel du formulaire)."""

    permission_classes = [AllowAny]
    authentication_classes = []
    serializer_class = PublicLocationSerializer
    pagination_class = None

    def get_queryset(self):
        org = get_public_organization(self.request)
        return Location.objects.filter(organization=org, is_active=True)


class ResponseTemplateListView(ListAPIView):
    """Modèles de réponse actifs (pour le personnel de traitement des cas)."""

    permission_classes = [IsAuthenticatedActive]
    serializer_class = ResponseTemplateSerializer
    pagination_class = None

    def get_queryset(self):
        return ResponseTemplate.objects.filter(
            organization=self.request.user.organization, is_active=True
        )
