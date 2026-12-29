import pytest
from rest_framework.test import APIClient

from app.access.adapter.outbound.relational_db.models.user import User
from app.organization.adapter.outbound.relational_db.models.organization import Organization
from app.organization.adapter.outbound.relational_db.models.organization_member import (
    OrganizationMember,
)

pytestmark = pytest.mark.django_db


@pytest.fixture
def invitation() -> OrganizationMember:
    organization = Organization.objects.create(name="Acme")
    user = User.objects.create_user(email="jan@example.com", password="secret")
    return OrganizationMember.objects.create(organization=organization, user=user)


def _client(user: User) -> APIClient:
    client = APIClient()
    client.force_login(user)
    return client


def _url(invitation: OrganizationMember, answer: str) -> str:
    return f"/api/organization/{invitation.organization_id}/invitation/{answer}/"


@pytest.mark.parametrize(("answer", "expected"), [("accept", "active"), ("decline", "left")])
def test_the_invited_user_answers_once(invitation: OrganizationMember, answer: str, expected: str) -> None:
    client = _client(invitation.user)

    response = client.post(_url(invitation, answer))

    assert response.status_code == 200
    assert response.json()["status"] == expected
    assert (response.json()["joined_at"] is not None) == (answer == "accept")
    invitation.refresh_from_db()
    assert invitation.status == expected

    again = client.post(_url(invitation, answer))
    assert again.status_code == 409
    assert again.json()["code"] == "organization.invitation_not_pending"


@pytest.mark.parametrize("answer", ["accept", "decline"])
def test_another_user_gets_404(invitation: OrganizationMember, answer: str) -> None:
    other = User.objects.create_user(email="ola@example.com", password="secret")

    response = _client(other).post(_url(invitation, answer))

    assert response.status_code == 404
    invitation.refresh_from_db()
    assert invitation.status == "invited"


@pytest.mark.parametrize(("answer", "expected"), [("accept", "active"), ("decline", "left")])
def test_a_member_invited_by_account_email_answers(answer: str, expected: str) -> None:
    organization = Organization.objects.create(name="Acme")
    invitee = User.objects.create_user(email="jan@example.com", password="secret")
    admin = _client(User.objects.create_superuser(email="admin@example.com", password="secret"))
    members_url = f"/api/organization/{organization.pk}/members/"
    added = admin.post(members_url, {"account_email": invitee.email})
    assert added.status_code == 201

    response = _client(invitee).post(f"/api/organization/{organization.pk}/invitation/{answer}/")

    assert response.status_code == 200
    listed = admin.get(members_url, {"status": expected}).json()["items"]
    assert [item["id"] for item in listed] == [added.json()["id"]]


def test_an_anonymous_user_is_rejected(invitation: OrganizationMember) -> None:
    assert APIClient().post(_url(invitation, "accept")).status_code == 401
