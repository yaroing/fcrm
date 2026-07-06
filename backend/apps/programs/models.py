from django.db import models

from apps.core.enums import FeedbackType, Language, LocationLevel, Priority
from apps.core.models import OrganizationScopedModel


class Program(OrganizationScopedModel):
    """Programme/projet humanitaire concerné par un feedback."""

    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    # SLA par défaut du programme (heures). Les SLAConfig affinent par type.
    sla_standard_hours = models.PositiveIntegerField(default=72)
    sla_urgent_hours = models.PositiveIntegerField(default=24)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta(OrganizationScopedModel.Meta):
        ordering = ["name"]

    def __str__(self):
        return self.name


class Location(OrganizationScopedModel):
    """Zone géographique (hiérarchique : pays > région > district > site)."""

    name = models.CharField(max_length=200)
    parent = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="children",
    )
    level = models.CharField(
        max_length=16, choices=LocationLevel.choices, default=LocationLevel.SITE
    )
    is_active = models.BooleanField(default=True)

    class Meta(OrganizationScopedModel.Meta):
        ordering = ["name"]

    def __str__(self):
        return self.name


class SLAConfig(OrganizationScopedModel):
    """
    Délai de traitement (heures) configurable par type de feedback et priorité.
    Utilisé pour calculer Feedback.due_at et détecter les retards.
    """

    feedback_type = models.CharField(max_length=16, choices=FeedbackType.choices)
    priority = models.CharField(
        max_length=16, choices=Priority.choices, default=Priority.NORMAL
    )
    hours = models.PositiveIntegerField(default=72)
    is_active = models.BooleanField(default=True)

    class Meta(OrganizationScopedModel.Meta):
        verbose_name = "Configuration SLA"
        verbose_name_plural = "Configurations SLA"
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "feedback_type", "priority"],
                name="unique_sla_per_type_priority",
            )
        ]

    def __str__(self):
        return f"{self.feedback_type}/{self.priority} = {self.hours}h"


class ResponseTemplate(OrganizationScopedModel):
    """Modèle de réponse réutilisable, par catégorie et langue."""

    name = models.CharField(max_length=200)
    feedback_type = models.CharField(
        max_length=16, choices=FeedbackType.choices, blank=True
    )
    language = models.CharField(
        max_length=5, choices=Language.choices, default=Language.FR
    )
    content = models.TextField()
    is_active = models.BooleanField(default=True)

    class Meta(OrganizationScopedModel.Meta):
        ordering = ["name"]

    def __str__(self):
        return self.name
