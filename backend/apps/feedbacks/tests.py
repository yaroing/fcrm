"""Tests du Sprint 1 — collecte multicanal et classification."""
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import Organization, User
from apps.classification.models import Keyword
from apps.core.enums import Channel, FeedbackType, Role, Status
from apps.feedbacks.models import Feedback, Submitter
from apps.programs.models import Program


@pytest.fixture
def org(db):
    return Organization.objects.create(name="ONG Test", slug="ong-test")


@pytest.fixture
def program(org):
    return Program.objects.create(organization=org, name="Distribution")


@pytest.fixture
def sensitive_kw(org):
    return Keyword.objects.create(
        organization=org, keyword="abus", language="fr", is_sensitive=True
    )


@pytest.fixture
def client():
    return APIClient()


# Le résolveur d'org public utilise DEFAULT_ORG_SLUG ; on cible l'org via ?org_slug.
def submit(client, org, **payload):
    return client.post(
        f"/api/v1/feedbacks/?org_slug={org.slug}", payload, format="json"
    )


@pytest.mark.django_db
def test_public_submission_creates_feedback(client, org, program):
    resp = submit(
        client, org,
        feedback_type=FeedbackType.PLAINTE,
        program=str(program.id),
        message="Je n'ai pas reçu ma ration.",
        is_anonymous=True,
    )
    assert resp.status_code == 201, resp.content
    assert resp.data["tracking_code"].startswith("ONG-")
    fb = Feedback.objects.get(tracking_code=resp.data["tracking_code"])
    assert fb.status == Status.RECU
    assert fb.channel == Channel.WEB
    assert fb.feedback_type == FeedbackType.PLAINTE
    assert fb.due_at is not None  # SLA calculé


@pytest.mark.django_db
def test_tracking_codes_are_unique(client, org, program):
    codes = set()
    for _ in range(5):
        r = submit(client, org, message="Test", is_anonymous=True)
        codes.add(r.data["tracking_code"])
    assert len(codes) == 5


@pytest.mark.django_db
def test_anonymous_stores_no_personal_data(client, org):
    r = submit(client, org, message="Message anonyme", is_anonymous=True,
               name="Ne doit pas être stocké", phone="0600000000")
    assert r.status_code == 201
    sub = Submitter.objects.get(feedback__tracking_code=r.data["tracking_code"])
    assert sub.is_anonymous is True
    assert not sub.name and not sub.phone and not sub.email


@pytest.mark.django_db
def test_consent_required_when_contact_provided(client, org):
    r = submit(client, org, message="Avec contact", is_anonymous=False,
               name="Fatima", phone="0612345678", consent_given=False)
    assert r.status_code == 400
    assert "consent_given" in r.data


@pytest.mark.django_db
def test_consent_ok_stores_contact(client, org):
    r = submit(client, org, message="Avec consentement", is_anonymous=False,
               phone="0612345678", consent_given=True)
    assert r.status_code == 201
    sub = Submitter.objects.get(feedback__tracking_code=r.data["tracking_code"])
    assert sub.phone == "0612345678"
    assert sub.consent_given is True
    assert sub.consent_date is not None


@pytest.mark.django_db
def test_sensitive_keyword_isolates_feedback(client, org, sensitive_kw):
    r = submit(client, org, message="Je signale un abus grave.", is_anonymous=True)
    assert r.status_code == 201
    fb = Feedback.objects.get(tracking_code=r.data["tracking_code"])
    assert fb.is_sensitive is True
    assert "abus" in fb.sensitive_reason


@pytest.mark.django_db
def test_non_sensitive_stays_standard(client, org, sensitive_kw):
    r = submit(client, org, message="Merci pour votre aide.", is_anonymous=True)
    fb = Feedback.objects.get(tracking_code=r.data["tracking_code"])
    assert fb.is_sensitive is False


@pytest.mark.django_db
def test_public_tracking(client, org, program):
    r = submit(client, org, feedback_type=FeedbackType.QUESTION,
               program=str(program.id), message="Quand la distribution ?",
               is_anonymous=True)
    code = r.data["tracking_code"]
    track = client.get(f"/api/v1/feedbacks/track/{code}/?org_slug={org.slug}")
    assert track.status_code == 200
    assert track.data["status"] == Status.RECU
    assert track.data["program"] == "Distribution"
    assert track.data["response"] is None


@pytest.mark.django_db
def test_sms_simulate_creates_feedback(client, org):
    r = client.post(
        f"/api/v1/sms/simulate/?org_slug={org.slug}",
        {"sender": "+22790000000", "body": "Pas d'eau au camp."},
        format="json",
    )
    assert r.status_code == 201, r.content
    fb = Feedback.objects.get(tracking_code=r.data["tracking_code"])
    assert fb.channel == Channel.SMS
    sub = fb.submitter
    assert sub.phone == "+22790000000"


@pytest.mark.django_db
def test_agent_submission_requires_auth(client, org, program):
    # Sans token -> 401
    r = client.post("/api/v1/feedbacks/agent/", {"message": "x"}, format="json")
    assert r.status_code in (401, 403)


@pytest.mark.django_db
def test_agent_submission_sets_channel_and_creator(client, org, program):
    agent = User.objects.create(
        username="agent1", role=Role.AGENT_TERRAIN, organization=org
    )
    agent.set_password("x")
    agent.save()
    client.force_authenticate(agent)
    r = client.post(
        "/api/v1/feedbacks/agent/",
        {"message": "Recueilli en entretien", "feedback_type": FeedbackType.SUGGESTION,
         "program": str(program.id), "is_anonymous": True},
        format="json",
    )
    assert r.status_code == 201, r.content
    fb = Feedback.objects.get(tracking_code=r.data["tracking_code"])
    assert fb.channel == Channel.AGENT
    assert fb.created_by_id == agent.id
