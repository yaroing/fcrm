"""
Résolution de l'organisation pour les endpoints PUBLICS (sans utilisateur).

Ordre de résolution : paramètre `?org_slug=`, puis en-tête `X-Org-Slug`, puis
l'organisation par défaut (`DEFAULT_ORG_SLUG`). Permet un déploiement mono-ONG
sans friction tout en restant prêt pour le multi-tenant.
"""
from django.conf import settings
from rest_framework.exceptions import NotFound


def get_public_organization(request):
    from apps.accounts.models import Organization

    slug = (
        request.query_params.get("org_slug")
        or request.headers.get("X-Org-Slug")
        or settings.DEFAULT_ORG_SLUG
    )
    try:
        return Organization.objects.get(slug=slug, is_active=True)
    except Organization.DoesNotExist:
        raise NotFound("Organisation introuvable.")
