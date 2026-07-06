"""Sprint P1 — envoi réel d'email (mode REAL)."""
import pytest
from django.core import mail

from apps.core.enums import DeliveryStatus, SentVia
from apps.notifications.services import create_notification


@pytest.mark.django_db
def test_real_mode_sends_email(settings):
    settings.NOTIFICATIONS_MODE = "REAL"
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    notif = create_notification(
        recipient="beneficiaire@example.org", channel=SentVia.EMAIL,
        content="Votre message a été reçu (réf. ONG-2026-0001).",
    )
    assert len(mail.outbox) == 1
    assert mail.outbox[0].to == ["beneficiaire@example.org"]
    assert notif.status == DeliveryStatus.SENT


@pytest.mark.django_db
def test_simulated_mode_does_not_send(settings):
    settings.NOTIFICATIONS_MODE = "SIMULATED"
    notif = create_notification(
        recipient="x@example.org", channel=SentVia.EMAIL, content="test",
    )
    assert len(mail.outbox) == 0
    assert notif.status == DeliveryStatus.SIMULATED


@pytest.mark.django_db
def test_real_mode_sms_marked_failed(settings):
    settings.NOTIFICATIONS_MODE = "REAL"
    notif = create_notification(
        recipient="+22790000000", channel=SentVia.SMS, content="test",
    )
    # Pas de passerelle SMS en V1 -> échec maîtrisé, pas d'email.
    assert notif.status == DeliveryStatus.FAILED
    assert len(mail.outbox) == 0
