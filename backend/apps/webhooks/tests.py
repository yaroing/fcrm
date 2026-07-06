"""Sprint 4 — webhook SMS (format Twilio) et simulateur."""
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import Organization
from apps.core.enums import Channel
from apps.feedbacks.models import Feedback


@pytest.fixture
def org(db):
    return Organization.objects.create(name="ONG", slug="ong")


@pytest.mark.django_db
def test_twilio_webhook_creates_feedback(org):
    client = APIClient()
    r = client.post(
        f"/api/v1/webhooks/sms/?org_slug={org.slug}",
        {"From": "+22790000001", "Body": "Pas de distribution cette semaine"},
        format="json",
    )
    assert r.status_code == 200, r.content
    fb = Feedback.objects.get(tracking_code=r.data["tracking_code"])
    assert fb.channel == Channel.SMS
    assert fb.submitter.phone == "+22790000001"


@pytest.mark.django_db
def test_twilio_webhook_missing_fields(org):
    client = APIClient()
    r = client.post(
        f"/api/v1/webhooks/sms/?org_slug={org.slug}", {"From": "+227"}, format="json"
    )
    assert r.status_code == 400


@pytest.mark.django_db
def test_unknown_org_slug_404(db):
    client = APIClient()
    r = client.post(
        "/api/v1/sms/simulate/?org_slug=inexistant",
        {"sender": "+227", "body": "test"},
        format="json",
    )
    assert r.status_code == 404
