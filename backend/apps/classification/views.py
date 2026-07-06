from rest_framework import viewsets

from apps.core.mixins import OrganizationScopedQuerysetMixin
from apps.core.permissions import IsAdmin

from .models import Keyword
from .serializers import KeywordSerializer


class KeywordViewSet(OrganizationScopedQuerysetMixin, viewsets.ModelViewSet):
    """Gestion des mots-clés de classification / sensibles (ADMIN)."""

    permission_classes = [IsAdmin]
    queryset = Keyword.objects.all()
    serializer_class = KeywordSerializer
    search_fields = ["keyword"]
    filterset_fields = ["language", "is_sensitive", "is_active"]
