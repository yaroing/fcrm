"""Sprint 3 — administration (RBAC ADMIN, hachage mot de passe, scoping org)."""
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import Organization, User
from apps.core.enums import Role
from apps.programs.models import Program, ResponseTemplate


@pytest.fixture
def org(db):
    return Organization.objects.create(name="ONG", slug="ong")


def mkuser(org, role, name):
    u = User.objects.create(username=name, role=role, organization=org)
    u.set_password("x"); u.save()
    return u


def auth(u):
    c = APIClient(); c.force_authenticate(u); return c


@pytest.mark.django_db
def test_admin_can_create_program(org):
    admin = mkuser(org, Role.ADMIN, "admin")
    r = auth(admin).post("/api/v1/admin/programs/", {"name": "Nutrition"}, format="json")
    assert r.status_code == 201
    p = Program.objects.get(id=r.data["id"])
    assert p.organization_id == org.id  # cloisonné automatiquement


@pytest.mark.django_db
def test_non_admin_cannot_create_program(org):
    sup = mkuser(org, Role.SUPERVISEUR, "sup")
    r = auth(sup).post("/api/v1/admin/programs/", {"name": "X"}, format="json")
    assert r.status_code == 403


@pytest.mark.django_db
def test_org_scoping_on_list(org):
    other = Organization.objects.create(name="Autre", slug="autre")
    Program.objects.create(organization=org, name="A")
    Program.objects.create(organization=other, name="B")
    admin = mkuser(org, Role.ADMIN, "admin")
    r = auth(admin).get("/api/v1/admin/programs/")
    names = [p["name"] for p in r.data["results"]]
    assert "A" in names and "B" not in names


@pytest.mark.django_db
def test_response_templates_listed_for_case_staff(org):
    ResponseTemplate.objects.create(organization=org, name="Clôture", content="Merci.")
    mgr = mkuser(org, Role.GESTIONNAIRE, "mgr")
    r = auth(mgr).get("/api/v1/response-templates/")
    assert r.status_code == 200
    assert any(t["name"] == "Clôture" for t in r.data)


@pytest.mark.django_db
def test_create_user_hashes_password(org):
    admin = mkuser(org, Role.ADMIN, "admin")
    r = auth(admin).post(
        "/api/v1/admin/users/",
        {"username": "newagent", "role": Role.AGENT_TERRAIN, "password": "Secret123!"},
        format="json",
    )
    assert r.status_code == 201
    u = User.objects.get(username="newagent")
    assert u.organization_id == org.id
    assert u.password != "Secret123!"  # haché
    assert u.check_password("Secret123!")


@pytest.mark.django_db
def test_delete_user_deactivates(org):
    admin = mkuser(org, Role.ADMIN, "admin")
    target = mkuser(org, Role.GESTIONNAIRE, "target")
    r = auth(admin).delete(f"/api/v1/admin/users/{target.id}/")
    assert r.status_code == 204
    target.refresh_from_db()
    assert target.is_active is False  # désactivé, pas supprimé
    assert User.objects.filter(id=target.id).exists()
