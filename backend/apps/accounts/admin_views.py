from rest_framework import viewsets
from rest_framework.response import Response

from apps.core.mixins import OrganizationScopedQuerysetMixin
from apps.core.permissions import IsAdmin

from .models import User
from .serializers import UserAdminSerializer


class UserAdminViewSet(OrganizationScopedQuerysetMixin, viewsets.ModelViewSet):
    """
    Gestion des utilisateurs (ADMIN), cloisonnée par organisation.
    La suppression DÉSACTIVE l'utilisateur (is_active=False) au lieu de le
    supprimer, afin de préserver l'intégrité de l'audit trail.
    """

    permission_classes = [IsAdmin]
    serializer_class = UserAdminSerializer
    queryset = User.objects.all().order_by("username")
    search_fields = ["username", "email"]
    filterset_fields = ["role", "is_active"]

    def destroy(self, request, *args, **kwargs):
        user = self.get_object()
        user.is_active = False
        user.save(update_fields=["is_active"])
        return Response(status=204)
