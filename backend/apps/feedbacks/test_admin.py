"""Sprint 2 — traitement des cas non sensibles (liste, workflow, clôture)."""
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import Organization, User
from apps.core.enums import FeedbackType, Role, Status
from apps.feedbacks.models import Feedback, Response, Submitter
from apps.programs.models import Program


@pytest.fixture
def org(db):
    return Organization.objects.create(name="ONG Test", slug="ong-test")


@pytest.fixture
def program(org):
    return Program.objects.create(organization=org, name="Distribution")


def make_user(org, role, username):
    u = User.objects.create(username=username, role=role, organization=org)
    u.set_password("x")
    u.save()
    return u


def make_feedback(org, program, *, status=Status.RECU, sensitive=False, phone=None):
    fb = Feedback.objects.create(
        organization=org, tracking_code=f"ONG-T-{Feedback.objects.count()+1:04d}",
        channel="WEB", feedback_type=FeedbackType.PLAINTE, program=program,
        message="msg", status=status, is_sensitive=sensitive,
    )
    Submitter.objects.create(feedback=fb, is_anonymous=not phone, phone=phone)
    return fb


@pytest.fixture
def manager(org):
    return make_user(org, Role.GESTIONNAIRE, "mgr")


@pytest.fixture
def supervisor(org):
    return make_user(org, Role.SUPERVISEUR, "sup")


@pytest.fixture
def agent(org):
    return make_user(org, Role.AGENT_TERRAIN, "agt")


def auth(user):
    c = APIClient()
    c.force_authenticate(user)
    return c


@pytest.mark.django_db
def test_list_excludes_sensitive(org, program, manager):
    make_feedback(org, program)
    make_feedback(org, program, sensitive=True)
    resp = auth(manager).get("/api/v1/admin/feedbacks/")
    assert resp.status_code == 200
    assert resp.data["count"] == 1  # le cas sensible est isolé (PSEA)


@pytest.mark.django_db
def test_agent_cannot_access_admin_list(org, program, agent):
    resp = auth(agent).get("/api/v1/admin/feedbacks/")
    assert resp.status_code == 403


@pytest.mark.django_db
def test_sensitive_detail_not_accessible_in_standard(org, program, supervisor):
    fb = make_feedback(org, program, sensitive=True)
    resp = auth(supervisor).get(f"/api/v1/admin/feedbacks/{fb.id}/")
    assert resp.status_code == 404  # invisible hors module PSEA


@pytest.mark.django_db
def test_valid_transition(org, program, manager):
    fb = make_feedback(org, program, status=Status.RECU)
    resp = auth(manager).post(
        f"/api/v1/admin/feedbacks/{fb.id}/transition/", {"status": Status.EN_ANALYSE},
        format="json",
    )
    assert resp.status_code == 200
    fb.refresh_from_db()
    assert fb.status == Status.EN_ANALYSE
    assert fb.actions.filter(action_type="STATUS_CHANGE").exists()


@pytest.mark.django_db
def test_invalid_transition_rejected(org, program, manager):
    fb = make_feedback(org, program, status=Status.RECU)
    resp = auth(manager).post(
        f"/api/v1/admin/feedbacks/{fb.id}/transition/", {"status": Status.CLOTURE},
        format="json",
    )
    assert resp.status_code == 400


@pytest.mark.django_db
def test_assign_requires_supervisor(org, program, manager, supervisor):
    fb = make_feedback(org, program)
    # Gestionnaire -> interdit
    r1 = auth(manager).post(
        f"/api/v1/admin/feedbacks/{fb.id}/assign/", {"user_id": str(manager.id)},
        format="json",
    )
    assert r1.status_code == 403
    # Superviseur -> OK, statut passe à ASSIGNE
    r2 = auth(supervisor).post(
        f"/api/v1/admin/feedbacks/{fb.id}/assign/", {"user_id": str(manager.id)},
        format="json",
    )
    assert r2.status_code == 200
    fb.refresh_from_db()
    assert fb.assigned_to_id == manager.id
    assert fb.status == Status.ASSIGNE


@pytest.mark.django_db
def test_close_blocked_without_response(org, program, manager):
    fb = make_feedback(org, program, status=Status.TRAITE)
    resp = auth(manager).post(
        f"/api/v1/admin/feedbacks/{fb.id}/close/", {"response_content": "   "},
        format="json",
    )
    assert resp.status_code == 400
    fb.refresh_from_db()
    assert fb.status == Status.TRAITE  # non clôturé


@pytest.mark.django_db
def test_close_requires_traite_state(org, program, manager):
    fb = make_feedback(org, program, status=Status.RECU)
    resp = auth(manager).post(
        f"/api/v1/admin/feedbacks/{fb.id}/close/", {"response_content": "Réponse"},
        format="json",
    )
    assert resp.status_code == 400  # doit être TRAITE d'abord


@pytest.mark.django_db
def test_close_success_creates_response_and_notification(org, program, manager):
    fb = make_feedback(org, program, status=Status.TRAITE, phone="+22790000000")
    resp = auth(manager).post(
        f"/api/v1/admin/feedbacks/{fb.id}/close/",
        {"response_content": "Votre cas a été traité."}, format="json",
    )
    assert resp.status_code == 200
    fb.refresh_from_db()
    assert fb.status == Status.CLOTURE
    assert fb.closed_at is not None
    assert Response.objects.filter(feedback=fb).exists()
    assert fb.notifications.filter(channel="SMS").exists()


@pytest.mark.django_db
def test_refer_creates_referral_and_action(org, program, manager):
    fb = make_feedback(org, program, status=Status.RECU)
    resp = auth(manager).post(
        f"/api/v1/admin/feedbacks/{fb.id}/refer/",
        {"service_name": "Service médical", "contact": "+22790", "consent_documented": True},
        format="json",
    )
    assert resp.status_code == 200, resp.content
    assert fb.referrals.count() == 1
    assert fb.referrals.first().service_name == "Service médical"
    assert fb.actions.filter(action_type="REFERENCE").exists()
    # le référencement apparaît dans le détail
    detail = auth(manager).get(f"/api/v1/admin/feedbacks/{fb.id}/")
    assert len(detail.data["referrals"]) == 1


@pytest.mark.django_db
def test_reopen_requires_supervisor(org, program, manager, supervisor):
    fb = make_feedback(org, program, status=Status.TRAITE, phone="+22790000000")
    auth(manager).post(
        f"/api/v1/admin/feedbacks/{fb.id}/close/", {"response_content": "ok"},
        format="json",
    )
    fb.refresh_from_db()
    # Gestionnaire ne peut pas rouvrir
    assert auth(manager).post(f"/api/v1/admin/feedbacks/{fb.id}/reopen/", {}, format="json").status_code == 403
    # Superviseur peut
    r = auth(supervisor).post(f"/api/v1/admin/feedbacks/{fb.id}/reopen/", {}, format="json")
    assert r.status_code == 200
    fb.refresh_from_db()
    assert fb.status == Status.ROUVERT
    assert fb.closed_at is None
