from rest_framework import viewsets

from apps.core.mixins import OrganizationScopedQuerysetMixin
from apps.core.permissions import IsAdmin

from .models import Location, Program, ResponseTemplate, SLAConfig
from .serializers import (
    LocationSerializer,
    ProgramSerializer,
    ResponseTemplateSerializer,
    SLAConfigSerializer,
)


class _AdminScopedViewSet(OrganizationScopedQuerysetMixin, viewsets.ModelViewSet):
    """Base : CRUD réservé à l'ADMIN, cloisonné par organisation."""

    permission_classes = [IsAdmin]


class ProgramViewSet(_AdminScopedViewSet):
    queryset = Program.objects.all()
    serializer_class = ProgramSerializer
    search_fields = ["name"]


class LocationViewSet(_AdminScopedViewSet):
    queryset = Location.objects.all()
    serializer_class = LocationSerializer
    search_fields = ["name"]


class SLAConfigViewSet(_AdminScopedViewSet):
    queryset = SLAConfig.objects.all()
    serializer_class = SLAConfigSerializer


class ResponseTemplateViewSet(_AdminScopedViewSet):
    queryset = ResponseTemplate.objects.all()
    serializer_class = ResponseTemplateSerializer
    search_fields = ["name"]
