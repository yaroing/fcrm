"""Tests des tâches planifiées : alerte SLA et purge de rétention."""
import pytest
from django.utils import timezone
from datetime import timedelta

from apps.accounts.models import Organization, User
from apps.core.enums import FeedbackType, Role, SentVia, Status
from apps.core.tasks import check_sla_overdue, purge_expired_data
from apps.feedbacks.models import Feedback, Submitter


@pytest.fixture
def org(db):
    return Organization.objects.create(name="ONG", slug="ong")


def mkfb(org, *, sensitive=False, status=Status.RECU, overdue=True):
    fb = Feedback.objects.create(
        organization=org, tracking_code=f"T{Feedback.objects.count()+1}",
        channel="WEB", feedback_type=FeedbackType.PLAINTE, message="m",
        status=status, is_sensitive=sensitive,
        due_at=timezone.now() - timedelta(hours=1) if overdue else timezone.now() + timedelta(hours=10),
    )
    Submitter.objects.create(feedback=fb, is_anonymous=True)
    return fb


@pytest.mark.django_db
def test_check_sla_alerts_supervisor_once(org):
    sup = User.objects.create(username="sup", role=Role.SUPERVISEUR, organization=org, email="sup@x.org")
    fb = mkfb(org)

    assert check_sla_overdue() == 1
    fb.refresh_from_db()
    assert fb.sla_alerted is True
    notif = fb.notifications.filter(channel=SentVia.EMAIL).first()
    assert notif is not None
    assert fb.tracking_code in notif.content
    assert "m" not in notif.content or "délai" in notif.content  # message neutre

    # Deuxième passage : plus d'alerte (anti-doublon)
    assert check_sla_overdue() == 0
    _ = sup


@pytest.mark.django_db
def test_check_sla_ignores_closed_and_on_time(org):
    User.objects.create(username="sup", role=Role.SUPERVISEUR, organization=org, email="s@x.org")
    mkfb(org, status=Status.CLOTURE)        # clôturé -> ignoré
    mkfb(org, overdue=False)                 # dans les délais -> ignoré
    assert check_sla_overdue() == 0


@pytest.mark.django_db
def test_sensitive_overdue_alerts_psea(org):
    User.objects.create(username="psea", role=Role.PSEA_FOCAL_POINT, organization=org, email="p@x.org")
    User.objects.create(username="sup", role=Role.SUPERVISEUR, organization=org, email="s@x.org")
    fb = mkfb(org, sensitive=True)
    check_sla_overdue()
    notif = fb.notifications.first()
    assert notif.recipient == "p@x.org"  # alerte au point focal PSEA, pas au superviseur


@pytest.mark.django_db
def test_purge_removes_expired(org, settings):
    settings.DATA_RETENTION_MONTHS = 24
    old = mkfb(org)
    recent = mkfb(org)
    # Vieillir artificiellement le 1er feedback au-delà de la rétention
    Feedback.objects.filter(id=old.id).update(received_at=timezone.now() - timedelta(days=800))

    assert purge_expired_data() == 1
    assert not Feedback.objects.filter(id=old.id).exists()
    assert Feedback.objects.filter(id=recent.id).exists()
