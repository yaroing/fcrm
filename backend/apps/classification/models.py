from django.db import models

from apps.core.enums import FeedbackType, Language
from apps.core.models import OrganizationScopedModel


class Keyword(OrganizationScopedModel):
    """
    Règle de classification par mot-clé. Modèle unifié :
      - is_sensitive=True  -> déclenche l'isolation PSEA (priorité absolue)
      - sinon `category`   -> oriente la classification par type
    Configurable par l'admin et par langue (FR/EN/Hausa).
    """

    keyword = models.CharField(max_length=120)
    language = models.CharField(
        max_length=5, choices=Language.choices, default=Language.FR
    )
    category = models.CharField(
        max_length=16,
        choices=FeedbackType.choices,
        blank=True,
        help_text="Catégorie suggérée si le mot-clé est non sensible.",
    )
    is_sensitive = models.BooleanField(default=False, db_index=True)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta(OrganizationScopedModel.Meta):
        ordering = ["language", "keyword"]
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "keyword", "language"],
                name="unique_keyword_per_lang",
            )
        ]

    def __str__(self):
        flag = "⚠ sensible" if self.is_sensitive else self.category or "—"
        return f"{self.keyword} [{self.language}] ({flag})"
