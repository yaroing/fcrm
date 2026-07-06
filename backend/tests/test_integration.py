"""
Sprint 4 — test d'intégration bout-en-bout (conformité AAP).

Vérifie la propriété de sécurité centrale : un feedback sensible soumis
publiquement est automatiquement isolé — absent de la file standard, présent
dans le module PSEA, et clôturé avec un message neutre.
"""
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import Organization, User
from apps.classification.models import Keyword
from apps.core.enums import Role, Status
from apps.feedbacks.models import Feedback


@pytest.fixture
def org(db):
    o = Organization.objects.create(name="ONG", slug="ong")
    Keyword.objects.create(organization=o, keyword="abus", language="fr", is_sensitive=True)
    return o


def staff(org, role, name):
    u = User.objects.create(username=name, role=role, organization=org)
    u.set_password("x"); u.save()
    c = APIClient(); c.force_authenticate(u)
    return c


@pytest.mark.django_db
def test_sensitive_feedback_full_isolation_flow(org):
    public = APIClient()

    # 1. Soumission publique d'un feedback sensible
    r = public.post(
        f"/api/v1/feedbacks/?org_slug={org.slug}",
        {"message": "Je signale un abus lors de la distribution", "is_anonymous": True},
        format="json",
    )
    assert r.status_code == 201
    code = r.data["tracking_code"]
    fb = Feedback.objects.get(tracking_code=code)
    assert fb.is_sensitive is True

    # 2. Invisible dans la file standard (gestionnaire)
    mgr = staff(org, Role.GESTIONNAIRE, "mgr")
    assert mgr.get("/api/v1/admin/feedbacks/").data["count"] == 0
    assert mgr.get(f"/api/v1/admin/feedbacks/{fb.id}/").status_code == 404

    # 3. Présent dans le module PSEA (point focal)
    psea = staff(org, Role.PSEA_FOCAL_POINT, "psea")
    assert psea.get("/api/v1/feedbacks/psea/").data["count"] == 1

    # 4. Clôture sécurisée -> message neutre
    psea.post(f"/api/v1/feedbacks/psea/{fb.id}/close/", {}, format="json")
    fb.refresh_from_db()
    assert fb.status == Status.CLOTURE
    assert "conformément à nos procédures" in fb.response.content

    # 5. Le suivi public reste fonctionnel
    track = public.get(f"/api/v1/feedbacks/track/{code}/?org_slug={org.slug}")
    assert track.status_code == 200
    assert track.data["status"] == Status.CLOTURE
