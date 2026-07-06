import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models

from apps.core.enums import Role


class Organization(models.Model):
    """
    Tenant : une ONG déployant la plateforme. Tous les objets métier sont
    cloisonnés par organisation (multi-tenant basique).
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=120, unique=True)
    settings = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class User(AbstractUser):
    """
    Utilisateur interne. Le rôle pilote le RBAC. `organization` rattache
    l'utilisateur à son ONG. Les bénéficiaires NE sont PAS des User
    (ils soumettent sans compte) — voir le modèle Submitter.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="users",
        null=True,
        blank=True,
    )
    role = models.CharField(
        max_length=32,
        choices=Role.choices,
        default=Role.AGENT_TERRAIN,
        db_index=True,
    )
    # NB : le rattachement à un programme (ex. superviseur d'un programme) est
    # géré via Feedback.program plutôt qu'un FK direct User -> Program, afin
    # d'éviter un cycle de dépendances de migration accounts <-> programs.
    phone = models.CharField(max_length=32, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["username"]

    def __str__(self):
        return f"{self.username} ({self.role})"

    # Raccourcis de rôle, utilisés par les permissions et le frontend.
    @property
    def is_admin_role(self):
        return self.role == Role.ADMIN

    @property
    def can_access_psea(self):
        return self.role in (Role.PSEA_FOCAL_POINT, Role.ADMIN)
