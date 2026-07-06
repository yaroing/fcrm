"""
Permissions RBAC vérifiées CÔTÉ SERVEUR (jamais uniquement côté frontend).

Le contrôle d'accès se fait à deux niveaux :
  1. Permission DRF (classes ci-dessous) : qui peut atteindre l'endpoint.
  2. Filtrage du queryset (mixins) : quelles lignes sont visibles.

C'est cette double barrière qui garantit notamment l'isolation PSEA.
"""
from rest_framework.permissions import BasePermission, SAFE_METHODS

from .enums import Role


class IsAuthenticatedActive(BasePermission):
    """Utilisateur authentifié ET actif."""

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.is_active)


class RolePermission(BasePermission):
    """Base : autorise si le rôle de l'utilisateur est dans `allowed_roles`."""

    allowed_roles: tuple = ()

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated and user.is_active):
            return False
        return user.role in self.allowed_roles


class IsAdmin(RolePermission):
    allowed_roles = (Role.ADMIN,)


class IsPSEAOrAdmin(RolePermission):
    """Accès au module PSEA en lecture (point focal ou admin auditeur)."""

    allowed_roles = (Role.PSEA_FOCAL_POINT, Role.ADMIN)


class IsPSEAFocal(RolePermission):
    """Traitement des cas sensibles : point focal PSEA uniquement (admin = lecture)."""

    allowed_roles = (Role.PSEA_FOCAL_POINT,)


class IsCaseStaff(RolePermission):
    """Personnel de traitement des cas NON sensibles."""

    allowed_roles = (Role.GESTIONNAIRE, Role.SUPERVISEUR, Role.ADMIN)


class IsSupervisorOrAdmin(RolePermission):
    allowed_roles = (Role.SUPERVISEUR, Role.ADMIN)


class CanSubmitFieldFeedback(RolePermission):
    """Saisie terrain : agents + personnel de cas."""

    allowed_roles = (Role.AGENT_TERRAIN, Role.GESTIONNAIRE, Role.SUPERVISEUR, Role.ADMIN)


class ReadOnly(BasePermission):
    def has_permission(self, request, view):
        return request.method in SAFE_METHODS
