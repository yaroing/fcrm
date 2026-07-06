from django.db import models
from encrypted_model_fields.fields import EncryptedCharField, EncryptedEmailField

from apps.core.enums import (
    ActionType,
    Channel,
    DeliveryStatus,
    FeedbackType,
    Language,
    Priority,
    SentVia,
    Status,
)
from apps.core.models import BaseModel, OrganizationScopedModel


class Feedback(OrganizationScopedModel):
    """
    Cas de feedback (table centrale). Le CONTENU est ici ; les données
    d'IDENTITÉ de l'auteur sont découplées dans Submitter (RGPD/minimisation).
    """

    tracking_code = models.CharField(max_length=32, unique=True, db_index=True)
    channel = models.CharField(max_length=24, choices=Channel.choices)
    feedback_type = models.CharField(
        max_length=16, choices=FeedbackType.choices, default=FeedbackType.PLAINTE
    )
    category = models.CharField(
        max_length=120, blank=True, help_text="Sous-catégorie thématique optionnelle."
    )
    program = models.ForeignKey(
        "programs.Program",
        on_delete=models.PROTECT,
        related_name="feedbacks",
        null=True,
        blank=True,
    )
    location = models.ForeignKey(
        "programs.Location",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="feedbacks",
    )
    message = models.TextField()
    language = models.CharField(max_length=5, choices=Language.choices, default=Language.FR)
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.RECU, db_index=True
    )
    priority = models.CharField(
        max_length=16, choices=Priority.choices, default=Priority.NORMAL
    )

    # --- Isolation PSEA ---------------------------------------------------
    is_sensitive = models.BooleanField(default=False, db_index=True)
    sensitive_reason = models.CharField(max_length=255, blank=True)

    # --- Affectation & traçabilité ---------------------------------------
    assigned_to = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_feedbacks",
        db_index=True,
    )
    created_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_feedbacks",
        help_text="Agent ayant saisi le cas (null si soumission publique).",
    )

    received_at = models.DateTimeField(auto_now_add=True, db_index=True)
    due_at = models.DateTimeField(null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    # Marque qu'une alerte de dépassement de SLA a déjà été émise (anti-doublon).
    sla_alerted = models.BooleanField(default=False)

    class Meta(OrganizationScopedModel.Meta):
        indexes = [
            models.Index(fields=["organization", "status"]),
            models.Index(fields=["organization", "is_sensitive"]),
            models.Index(fields=["program", "status"]),
        ]

    def __str__(self):
        return f"{self.tracking_code} ({self.status})"


class Submitter(BaseModel):
    """
    Données d'identification de l'auteur — SÉPARÉES du contenu et chiffrées.
    Toujours liée à un Feedback (1:1). Si anonyme, les champs perso restent vides.
    """

    feedback = models.OneToOneField(
        Feedback, on_delete=models.CASCADE, related_name="submitter"
    )
    is_anonymous = models.BooleanField(default=True)
    name = EncryptedCharField(max_length=200, blank=True, null=True)
    phone = EncryptedCharField(max_length=64, blank=True, null=True)
    email = EncryptedEmailField(blank=True, null=True)
    consent_given = models.BooleanField(default=False)
    consent_date = models.DateTimeField(null=True, blank=True)
    preferred_language = models.CharField(
        max_length=5, choices=Language.choices, default=Language.FR
    )
    preferred_channel = models.CharField(
        max_length=24, choices=SentVia.choices, default=SentVia.DISPLAY
    )

    def __str__(self):
        return f"Submitter<{self.feedback.tracking_code}>"

    @property
    def has_contact(self):
        return bool(self.phone or self.email)


class CaseAction(BaseModel):
    """
    Journal d'audit IMMUABLE : chaque transition, assignation, réponse, etc.
    crée une entrée. Aucune modification/suppression via l'API.
    """

    feedback = models.ForeignKey(
        Feedback, on_delete=models.CASCADE, related_name="actions"
    )
    actor = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="case_actions",
    )
    action_type = models.CharField(max_length=24, choices=ActionType.choices)
    old_status = models.CharField(max_length=16, blank=True)
    new_status = models.CharField(max_length=16, blank=True)
    description = models.TextField(blank=True)

    class Meta(BaseModel.Meta):
        ordering = ["created_at"]  # ordre chronologique pour l'historique

    def __str__(self):
        return f"{self.action_type} @ {self.feedback_id}"


class Response(BaseModel):
    """Réponse de clôture envoyée à l'auteur (obligatoire pour clôturer)."""

    feedback = models.OneToOneField(
        Feedback, on_delete=models.CASCADE, related_name="response"
    )
    content = models.TextField()
    sent_via = models.CharField(
        max_length=16, choices=SentVia.choices, default=SentVia.DISPLAY
    )
    delivery_status = models.CharField(
        max_length=16, choices=DeliveryStatus.choices, default=DeliveryStatus.PENDING
    )
    sent_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(
        "accounts.User", on_delete=models.SET_NULL, null=True, related_name="responses"
    )

    def __str__(self):
        return f"Response<{self.feedback_id}>"


class Referral(BaseModel):
    """Référencement vers un service externe (santé, protection, autorités)."""

    feedback = models.ForeignKey(
        Feedback, on_delete=models.CASCADE, related_name="referrals"
    )
    service_name = models.CharField(max_length=200)
    contact = EncryptedCharField(max_length=200, blank=True, null=True)
    notes = models.TextField(blank=True)
    consent_documented = models.BooleanField(default=False)
    referred_by = models.ForeignKey(
        "accounts.User", on_delete=models.SET_NULL, null=True, related_name="referrals"
    )

    def __str__(self):
        return f"Referral<{self.service_name}>"


class Attachment(BaseModel):
    """Pièce jointe (photo/document) liée à un feedback, max 5 Mo (validé en amont)."""

    feedback = models.ForeignKey(
        Feedback, on_delete=models.CASCADE, related_name="attachments"
    )
    file = models.FileField(upload_to="attachments/%Y/%m/")
    filename = models.CharField(max_length=255)
    content_type = models.CharField(max_length=120, blank=True)
    size = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.filename
