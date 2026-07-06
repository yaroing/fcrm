"""Tests smoke du Sprint 0 : l'infrastructure répond."""
import pytest
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_health_endpoint_ok():
    client = APIClient()
    resp = client.get("/api/health/")
    assert resp.status_code == 200
    assert resp.data["status"] == "ok"
    assert resp.data["database"] is True


@pytest.mark.django_db
def test_schema_available():
    client = APIClient()
    resp = client.get("/api/schema/")
    assert resp.status_code == 200
