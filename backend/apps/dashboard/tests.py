"""Sprint 3 — tableau de bord KPI."""
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import Organization, User
from apps.core.enums import FeedbackType, Role, Status
from apps.feedbacks.models import Feedback, Submitter


@pytest.fixture
def org(db):
    return Organization.objects.create(name="ONG", slug="ong")


def mkuser(org, role, name):
    u = User.objects.create(username=name, role=role, organization=org)
    u.set_password("x"); u.save()
    return u


def mkfb(org, *, sensitive=False, status=Status.RECU):
    fb = Feedback.objects.create(
        organization=org, tracking_code=f"T{Feedback.objects.count()+1}",
        channel="WEB", feedback_type=FeedbackType.PLAINTE, message="m",
        status=status, is_sensitive=sensitive,
    )
    Submitter.objects.create(feedback=fb, is_anonymous=True)
    return fb


def auth(u):
    c = APIClient(); c.force_authenticate(u); return c


@pytest.mark.django_db
def test_summary_excludes_sensitive_and_counts(org):
    mkfb(org); mkfb(org, status=Status.CLOTURE); mkfb(org, sensitive=True)
    sup = mkuser(org, Role.SUPERVISEUR, "sup")
    r = auth(sup).get("/api/v1/dashboard/summary/")
    assert r.status_code == 200
    assert r.data["total"] == 2  # le cas sensible est exclu
    assert "sensitive_count" not in r.data  # superviseur ne voit pas ce compteur


@pytest.mark.django_db
def test_summary_sensitive_count_admin_only(org):
    mkfb(org, sensitive=True)
    admin = mkuser(org, Role.ADMIN, "admin")
    r = auth(admin).get("/api/v1/dashboard/summary/")
    assert r.data["sensitive_count"] == 1


@pytest.mark.django_db
def test_dashboard_forbidden_for_agent(org):
    agent = mkuser(org, Role.AGENT_TERRAIN, "agt")
    assert auth(agent).get("/api/v1/dashboard/summary/").status_code == 403


@pytest.mark.django_db
def test_trends_returns_weeks(org):
    mkfb(org)
    sup = mkuser(org, Role.SUPERVISEUR, "sup")
    r = auth(sup).get("/api/v1/dashboard/trends/")
    assert r.status_code == 200
    assert len(r.data) == 8


@pytest.mark.django_db
def test_summary_is_cached(org):
    sup = mkuser(org, Role.SUPERVISEUR, "sup")
    mkfb(org)
    r1 = auth(sup).get("/api/v1/dashboard/summary/")
    assert r1.data["total"] == 1
    mkfb(org)  # nouveau cas
    r2 = auth(sup).get("/api/v1/dashboard/summary/")
    assert r2.data["total"] == 1  # toujours servi depuis le cache (TTL 60 s)


@pytest.mark.django_db
def test_by_program_and_sla_endpoints(org):
    mkfb(org); mkfb(org, status=Status.CLOTURE)
    sup = mkuser(org, Role.SUPERVISEUR, "sup")
    bp = auth(sup).get("/api/v1/dashboard/by-program/")
    assert bp.status_code == 200
    sla = auth(sup).get("/api/v1/dashboard/sla/")
    assert sla.status_code == 200
    assert "overdue_count" in sla.data and "by_status" in sla.data
