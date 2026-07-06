"""Sprint 2 — module PSEA : isolation, RBAC et clôture sécurisée."""
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import Organization, User
from apps.core.enums import FeedbackType, Role, Status
from apps.feedbacks.models import Feedback, Response, Submitter


@pytest.fixture
def org(db):
    return Organization.objects.create(name="ONG Test", slug="ong-test")


def make_user(org, role, username):
    u = User.objects.create(username=username, role=role, organization=org)
    u.set_password("x")
    u.save()
    return u


def make_sensitive(org, phone=None, status=Status.RECU):
    fb = Feedback.objects.create(
        organization=org, tracking_code=f"ONG-S-{Feedback.objects.count()+1:04d}",
        channel="WEB", feedback_type=FeedbackType.PLAINTE, message="abus",
        status=status, is_sensitive=True, sensitive_reason="mot-clé: abus",
    )
    Submitter.objects.create(feedback=fb, is_anonymous=not phone, phone=phone)
    return fb


def auth(user):
    c = APIClient()
    c.force_authenticate(user)
    return c


@pytest.mark.django_db
def test_psea_list_only_sensitive(org):
    make_sensitive(org)
    # un cas standard ne doit pas apparaître dans le module PSEA
    Feedback.objects.create(
        organization=org, tracking_code="ONG-STD-1", channel="WEB",
        feedback_type=FeedbackType.QUESTION, message="x", is_sensitive=False,
    )
    psea = make_user(org, Role.PSEA_FOCAL_POINT, "psea")
    resp = auth(psea).get("/api/v1/feedbacks/psea/")
    assert resp.status_code == 200
    assert resp.data["count"] == 1


@pytest.mark.django_db
@pytest.mark.parametrize("role", [Role.GESTIONNAIRE, Role.SUPERVISEUR, Role.AGENT_TERRAIN])
def test_non_psea_roles_forbidden(org, role):
    make_sensitive(org)
    user = make_user(org, role, f"u_{role}")
    resp = auth(user).get("/api/v1/feedbacks/psea/")
    assert resp.status_code == 403


@pytest.mark.django_db
def test_admin_read_only_cannot_close(org):
    fb = make_sensitive(org)
    admin = make_user(org, Role.ADMIN, "admin")
    # lecture OK
    assert auth(admin).get(f"/api/v1/feedbacks/psea/{fb.id}/").status_code == 200
    # mutation interdite (accès audit en lecture seule)
    r = auth(admin).post(f"/api/v1/feedbacks/psea/{fb.id}/close/", {}, format="json")
    assert r.status_code == 403


@pytest.mark.django_db
def test_psea_reclassify_moves_to_standard(org):
    fb = make_sensitive(org)
    psea = make_user(org, Role.PSEA_FOCAL_POINT, "psea")
    r = auth(psea).post(f"/api/v1/feedbacks/psea/{fb.id}/reclassify/",
                        {"reason": "faux positif"}, format="json")
    assert r.status_code == 200
    fb.refresh_from_db()
    assert fb.is_sensitive is False
    # désormais invisible dans le module PSEA
    assert auth(psea).get(f"/api/v1/feedbacks/psea/{fb.id}/").status_code == 404


@pytest.mark.django_db
def test_psea_close_is_neutral(org):
    fb = make_sensitive(org, phone="+22790000000")
    psea = make_user(org, Role.PSEA_FOCAL_POINT, "psea")
    r = auth(psea).post(f"/api/v1/feedbacks/psea/{fb.id}/close/", {}, format="json")
    assert r.status_code == 200
    fb.refresh_from_db()
    assert fb.status == Status.CLOTURE
    response = Response.objects.get(feedback=fb)
    assert "conformément à nos procédures" in response.content
    # la notification ne contient que le message neutre (jamais le contenu)
    notif = fb.notifications.first()
    assert notif is not None
    assert "abus" not in notif.content
