import pytest
from rest_framework.test import APIClient

from app.access.adapter.outbound.relational_db.models.user import User
from app.activity.adapter.outbound.relational_db.models.activity_log import ActivityLog
from app.notification.adapter.outbound.relational_db.models.notification import Notification
from app.organization.adapter.outbound.relational_db.models.organization import Organization
from app.organization.adapter.outbound.relational_db.models.organization_member import (
    OrganizationMember,
)

pytestmark = pytest.mark.django_db


@pytest.fixture
def organization() -> Organization:
    return Organization.objects.create(name="Acme")


@pytest.fixture
def invited() -> User:
    return User.objects.create_user(email="anna@example.com", password="secret")


@pytest.fixture
def client() -> APIClient:
    client = APIClient()
    client.force_login(User.objects.create_superuser(email="admin@example.com", password="secret"))
    return client


def test_inviting_a_user_stores_the_log_entry_and_the_notification(
    organization: Organization, invited: User, client: APIClient
) -> None:
    response = client.post(
        f"/api/organization/{organization.pk}/members/",
        {"account_email": "Anna@Example.com", "email": "anna@acme.pl"},
    )

    assert response.status_code == 201
    body = response.json()
    assert (body["user_id"], body["email"], body["status"]) == (invited.pk, "anna@acme.pl", "invited")
    member_id = body["id"]
    entry = ActivityLog.objects.get(entity_type="organization_member", entity_id=member_id)
    assert (entry.action, entry.actor_id) == ("invited", None)
    notification = Notification.objects.get(recipient_id=member_id)
    assert notification.activity_log_entry_id == entry.pk
    assert notification.content == {"organization_name": "Acme"}


def test_an_email_without_an_account_is_not_found(organization: Organization, client: APIClient) -> None:
    response = client.post(
        f"/api/organization/{organization.pk}/members/", {"account_email": "nobody@example.com"}
    )

    assert response.status_code == 404
    body = response.json()
    assert (body["code"], body["params"]) == (
        "organization.user_not_found",
        {"account_email": "nobody@example.com"},
    )
    assert not OrganizationMember.objects.exists()


def test_inviting_a_member_again_says_which_status_they_have(
    organization: Organization, invited: User, client: APIClient
) -> None:
    OrganizationMember.objects.create(organization=organization, user=invited, status="suspended")

    response = client.post(f"/api/organization/{organization.pk}/members/", {"account_email": invited.email})

    assert response.status_code == 409
    body = response.json()
    assert (body["code"], body["params"]["status"]) == ("organization.member_already_exists", "suspended")
    assert OrganizationMember.objects.count() == 1


@pytest.mark.parametrize(
    ("body", "field"),
    [
        ({"user_id": 1}, "account_email"),
        ({"account_email": "abc"}, "account_email"),
        ({"account_email": "anna@example.com", "email": "abc"}, "email"),
    ],
)
def test_an_invalid_request_names_the_wrong_field(
    organization: Organization, invited: User, client: APIClient, body: dict[str, object], field: str
) -> None:
    response = client.post(f"/api/organization/{organization.pk}/members/", body)

    assert response.status_code == 400
    assert list(response.json()) == [field]
    assert not OrganizationMember.objects.exists()
