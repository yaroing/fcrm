"""
Modèles de base réutilisables.

- BaseModel : clé primaire UUID + horodatage created_at/updated_at.
- OrganizationScopedModel : ajoute un FK organization (multi-tenant).
"""
import uuid

from django.db import models


class BaseModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
        ordering = ["-created_at"]


class OrganizationScopedModel(BaseModel):
    """Modèle rattaché à une organisation (cloisonnement multi-tenant)."""

    organization = models.ForeignKey(
        "accounts.Organization",
        on_delete=models.CASCADE,
        related_name="%(class)ss",
    )

    class Meta(BaseModel.Meta):
        abstract = True
