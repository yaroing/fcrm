from django.db import models

from apps.core.enums import DeliveryStatus, SentVia
from apps.core.models import BaseModel


class Notification(BaseModel):
    """
    Trace d'une notification (accusé de réception, clôture, alerte SLA…).

    RÈGLE PSEA : le `content` d'une notification liée à un cas sensible ne doit
    JAMAIS contenir le contenu de la plainte — uniquement un message neutre.
    """

    feedback = models.ForeignKey(
        "feedbacks.Feedback",
        on_delete=models.CASCADE,
        related_name="notifications",
        null=True,
        blank=True,
    )
    recipient = models.CharField(
        max_length=200, help_text="Téléphone/email (déjà déchiffré au moment de l'envoi)."
    )
    channel = models.CharField(max_length=16, choices=SentVia.choices)
    content = models.TextField()
    status = models.CharField(
        max_length=16, choices=DeliveryStatus.choices, default=DeliveryStatus.PENDING
    )
    sent_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.channel} -> {self.recipient} [{self.status}]"
