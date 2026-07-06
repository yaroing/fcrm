"""Sprint 0 : l'authentification JWT fonctionne de bout en bout."""
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import Organization, User
from apps.core.enums import Role


@pytest.fixture
def org(db):
    return Organization.objects.create(name="ONG Test", slug="ong-test")


@pytest.fixture
def admin_user(db, org):
    user = User.objects.create(username="admin_test", role=Role.ADMIN, organization=org)
    user.set_password("Secret12345!")
    user.save()
    return user


@pytest.mark.django_db
def test_login_returns_jwt_and_me_works(admin_user):
    client = APIClient()

    # 1. Login -> tokens
    resp = client.post(
        "/api/v1/auth/login/",
        {"username": "admin_test", "password": "Secret12345!"},
        format="json",
    )
    assert resp.status_code == 200, resp.content
    assert "access" in resp.data and "refresh" in resp.data

    # 2. /me protégé : refusé sans token
    assert client.get("/api/v1/auth/me/").status_code == 401

    # 3. /me avec token : renvoie le profil + rôle
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {resp.data['access']}")
    me = client.get("/api/v1/auth/me/")
    assert me.status_code == 200
    assert me.data["username"] == "admin_test"
    assert me.data["role"] == Role.ADMIN
    assert me.data["can_access_psea"] is True


@pytest.mark.django_db
def test_login_wrong_password_rejected(admin_user):
    client = APIClient()
    resp = client.post(
        "/api/v1/auth/login/",
        {"username": "admin_test", "password": "wrong"},
        format="json",
    )
    assert resp.status_code == 401


@pytest.mark.django_db
def test_login_is_throttled_after_too_many_attempts(admin_user):
    client = APIClient()
    codes = []
    for _ in range(12):
        r = client.post(
            "/api/v1/auth/login/",
            {"username": "admin_test", "password": "wrong"},
            format="json",
        )
        codes.append(r.status_code)
    # Au-delà de 10/min, la limitation renvoie 429 (anti-force brute).
    assert 429 in codes
