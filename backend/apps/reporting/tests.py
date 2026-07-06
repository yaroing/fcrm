"""Sprint 3 — exports CSV/PDF (cas sensibles exclus)."""
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import Organization, User
from apps.core.enums import FeedbackType, Role
from apps.feedbacks.models import Feedback, Submitter


@pytest.fixture
def org(db):
    return Organization.objects.create(name="ONG", slug="ong")


def mkuser(org, role, name):
    u = User.objects.create(username=name, role=role, organization=org)
    u.set_password("x"); u.save()
    return u


def mkfb(org, sensitive=False):
    fb = Feedback.objects.create(
        organization=org, tracking_code=f"T{Feedback.objects.count()+1}",
        channel="WEB", feedback_type=FeedbackType.PLAINTE, message="m",
        is_sensitive=sensitive,
    )
    Submitter.objects.create(feedback=fb, is_anonymous=True)
    return fb


def auth(u):
    c = APIClient(); c.force_authenticate(u); return c


@pytest.mark.django_db
def test_csv_excludes_sensitive(org):
    mkfb(org); mkfb(org); mkfb(org, sensitive=True)
    admin = mkuser(org, Role.ADMIN, "admin")
    r = auth(admin).get("/api/v1/exports/feedbacks.csv")
    assert r.status_code == 200
    assert r["Content-Type"].startswith("text/csv")
    body = b"".join(r.streaming_content).decode()  # réponse en flux
    lines = [ln for ln in body.splitlines() if ln.strip()]
    assert len(lines) == 1 + 2  # entête + 2 cas non sensibles


@pytest.mark.django_db
def test_csv_personal_columns_admin_only(org):
    mkfb(org)
    manager = mkuser(org, Role.GESTIONNAIRE, "mgr")
    # le gestionnaire n'a pas accès à l'export (SUPERVISEUR/ADMIN)
    assert auth(manager).get("/api/v1/exports/feedbacks.csv").status_code == 403


@pytest.mark.django_db
def test_pdf_export(org):
    mkfb(org)
    admin = mkuser(org, Role.ADMIN, "admin")
    r = auth(admin).get("/api/v1/exports/feedbacks.pdf")
    assert r.status_code == 200
    assert r["Content-Type"] == "application/pdf"
    assert r.content[:4] == b"%PDF"
