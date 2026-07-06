"""Sprint P1 — pièces jointes (upload public, téléchargement contrôlé, validation)."""
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APIClient

from apps.accounts.models import Organization, User
from apps.core.enums import FeedbackType, Role
from apps.feedbacks.models import Attachment, Feedback


@pytest.fixture
def org(db):
    return Organization.objects.create(name="ONG", slug="ong")


def png(name="photo.png", size=1024):
    return SimpleUploadedFile(name, b"x" * size, content_type="image/png")


@pytest.mark.django_db
def test_public_submission_with_attachment(org):
    client = APIClient()
    resp = client.post(
        f"/api/v1/feedbacks/?org_slug={org.slug}",
        {"message": "Avec photo", "is_anonymous": "true", "attachment": png()},
        format="multipart",
    )
    assert resp.status_code == 201, resp.content
    fb = Feedback.objects.get(tracking_code=resp.data["tracking_code"])
    assert fb.attachments.count() == 1
    assert fb.attachments.first().content_type == "image/png"


@pytest.mark.django_db
def test_attachment_too_large_rejected(org, settings):
    settings.ATTACHMENT_MAX_SIZE = 500  # 500 octets
    client = APIClient()
    resp = client.post(
        f"/api/v1/feedbacks/?org_slug={org.slug}",
        {"message": "Trop gros", "is_anonymous": "true", "attachment": png(size=2000)},
        format="multipart",
    )
    assert resp.status_code == 400
    assert "attachment" in resp.data


@pytest.mark.django_db
def test_attachment_wrong_type_rejected(org):
    client = APIClient()
    bad = SimpleUploadedFile("x.exe", b"MZ", content_type="application/x-msdownload")
    resp = client.post(
        f"/api/v1/feedbacks/?org_slug={org.slug}",
        {"message": "Mauvais type", "is_anonymous": "true", "attachment": bad},
        format="multipart",
    )
    assert resp.status_code == 400


@pytest.mark.django_db
def test_staff_can_download_attachment(org):
    # crée un feedback avec pièce jointe
    client = APIClient()
    r = client.post(
        f"/api/v1/feedbacks/?org_slug={org.slug}",
        {"message": "doc", "is_anonymous": "true", "attachment": png()},
        format="multipart",
    )
    fb = Feedback.objects.get(tracking_code=r.data["tracking_code"])
    att = fb.attachments.first()

    mgr = User.objects.create(username="mgr", role=Role.GESTIONNAIRE, organization=org)
    mgr.set_password("x"); mgr.save()
    staff = APIClient(); staff.force_authenticate(mgr)

    dl = staff.get(f"/api/v1/admin/feedbacks/{fb.id}/attachments/{att.id}/download/")
    assert dl.status_code == 200
    assert dl["Content-Disposition"].startswith("attachment")


@pytest.mark.django_db
def test_sensitive_attachment_not_downloadable_by_non_psea(org):
    fb = Feedback.objects.create(
        organization=org, tracking_code="ONG-S-1", channel="WEB",
        feedback_type=FeedbackType.PLAINTE, message="abus", is_sensitive=True,
    )
    att = Attachment.objects.create(feedback=fb, file=png(), filename="p.png", size=10)
    sup = User.objects.create(username="sup", role=Role.SUPERVISEUR, organization=org)
    sup.set_password("x"); sup.save()
    c = APIClient(); c.force_authenticate(sup)
    # le superviseur ne voit pas le cas sensible -> 404 (isolation)
    dl = c.get(f"/api/v1/admin/feedbacks/{fb.id}/attachments/{att.id}/download/")
    assert dl.status_code == 404
