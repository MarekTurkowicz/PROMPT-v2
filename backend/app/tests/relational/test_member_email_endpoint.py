from typing import Any

import pytest
from rest_framework.test import APIClient

from app.access.adapter.outbound.relational_db.models.user import User
from app.organization.adapter.outbound.relational_db.models.organization import Organization
from app.organization.adapter.outbound.relational_db.models.organization_member import (
    OrganizationMember,
)

pytestmark = pytest.mark.django_db


@pytest.fixture
def client() -> APIClient:
    client = APIClient()
    client.force_login(User.objects.create_superuser(email="admin@example.com", password="secret"))
    return client


def add_member(client: APIClient, email: str) -> Any:
    organization = Organization.objects.create(name="Acme")
    User.objects.create_user(email="jan@example.com", password="secret")
    url = f"/api/organization/{organization.pk}/members/"
    return client.post(url, {"account_email": "jan@example.com", "email": email}, format="json")


def test_member_email_is_stored_normalized(client: APIClient) -> None:
    response = add_member(client, "Jan@X.pl ")

    assert response.status_code == 201
    assert response.json()["email"] == "jan@x.pl"
    assert OrganizationMember.objects.get().email == "jan@x.pl"


# Django's EmailField accepts both of these, so only the domain can reject them
@pytest.mark.parametrize("email", ["jan@localhost", f"{'a' * 250}@x.pl"])
def test_email_rejected_by_the_domain_is_a_400(client: APIClient, email: str) -> None:
    response = add_member(client, email)

    assert response.status_code == 400
    assert response.json()["code"] == "shared.invalid_email"
    assert not OrganizationMember.objects.exists()


@pytest.mark.parametrize("account_email", ["jan@localhost", f"{'a' * 250}@x.pl"])
def test_account_email_rejected_by_the_domain_is_a_400(client: APIClient, account_email: str) -> None:
    organization = Organization.objects.create(name="Acme")

    response = client.post(
        f"/api/organization/{organization.pk}/members/", {"account_email": account_email}, format="json"
    )

    assert response.status_code == 400
    assert response.json()["code"] == "shared.invalid_email"
