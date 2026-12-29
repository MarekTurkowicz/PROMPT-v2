import pytest
from rest_framework.test import APIClient

from app.access.adapter.outbound.relational_db.models.user import User
from app.organization.adapter.outbound.relational_db.models.organization import Organization
from app.organization.adapter.outbound.relational_db.models.organization_member import (
    OrganizationMember,
)
from app.organization.core.domain.enums.member_status import MemberStatus

pytestmark = pytest.mark.django_db

ORGANIZATIONS = "/api/admin/organizations/"
USERS = "/api/admin/users/"
PASSWORD = "secret"


def make_user(email: str, **extra: bool) -> User:
    return User.objects.create_user(email=email, password=PASSWORD, **extra)


def client_of(user: User) -> APIClient:
    client = APIClient()
    client.force_login(user)
    return client


@pytest.fixture
def staff() -> User:
    return make_user("staff@example.com", is_staff=True)


@pytest.fixture
def member() -> User:
    return make_user("member@example.com")


@pytest.fixture
def organization(member: User) -> Organization:
    organization = Organization.objects.create(name="Acme", settings={"currency": "PLN", "extra": 1})
    OrganizationMember.objects.create(organization=organization, user=member, status=MemberStatus.ACTIVE)
    return organization


def projects_url(organization: Organization) -> str:
    return f"/api/project/organizations/{organization.pk}/projects/"


def set_active(staff: User, url: str, is_active: bool) -> int:
    return client_of(staff).patch(url, {"is_active": is_active}, format="json").status_code


def test_lists_organizations_in_pages(staff: User, organization: Organization) -> None:
    Organization.objects.create(name="Beta", is_active=False)

    body = client_of(staff).get(ORGANIZATIONS, {"limit": 1, "offset": 1}).json()

    assert (body["total"], body["limit"], body["offset"]) == (2, 1, 1)
    assert [(item["name"], item["is_active"]) for item in body["items"]] == [("Beta", False)]


def test_lists_accounts(staff: User, member: User) -> None:
    body = client_of(staff).get(USERS).json()

    assert body["total"] == 2
    assert body["items"][0] == {
        "id": member.pk,
        "email": "member@example.com",
        "first_name": "",
        "last_name": "",
        "is_active": True,
        "is_staff": False,
    }


@pytest.mark.parametrize(
    ("method", "url"),
    [
        ("get", ORGANIZATIONS),
        ("get", USERS),
        ("patch", ORGANIZATIONS + "1/"),
        ("patch", USERS + "1/"),
    ],
)
def test_admin_endpoints_are_for_staff_only(member: User, method: str, url: str) -> None:
    response = getattr(client_of(member), method)(url, {"is_active": False}, format="json")

    assert response.status_code == 403
    assert response.json()["code"] == "access.staff_required"
    assert getattr(APIClient(), method)(url).status_code == 401


def test_blocked_account_cannot_log_in_and_loses_its_session(staff: User, member: User) -> None:
    session = client_of(member)
    credentials = {"email": member.email, "password": PASSWORD}

    assert set_active(staff, f"{USERS}{member.pk}/", False) == 200

    login = APIClient().post("/api/access/login/", credentials, format="json")
    assert (login.status_code, login.json()["code"]) == (401, "access.invalid_credentials")
    assert session.get("/api/access/me/").status_code == 401

    assert set_active(staff, f"{USERS}{member.pk}/", True) == 200
    assert APIClient().post("/api/access/login/", credentials, format="json").status_code == 200


def test_blocking_an_organization_forbids_members_and_keeps_data(
    staff: User, member: User, organization: Organization
) -> None:
    url = f"{ORGANIZATIONS}{organization.pk}/"
    client = client_of(member)
    before = Organization.objects.values("name", "tax_id", "settings", "created_at").get()

    assert set_active(staff, url, False) == 200

    response = client.get(projects_url(organization))
    assert (response.status_code, response.json()["code"]) == (
        403,
        "access.organization_blocked",
    )
    assert client_of(make_user("outsider@example.com")).get(projects_url(organization)).status_code == 404
    assert Organization.objects.values("name", "tax_id", "settings", "created_at").get() == before
    assert OrganizationMember.objects.get().status == MemberStatus.ACTIVE

    assert set_active(staff, url, True) == 200
    # The member has no role, so this 403 comes from the missing permission, not from the block.
    assert client.get(projects_url(organization)).json()["code"] == "access.access_denied"


def test_blocking_an_organization_forbids_the_notification_inbox(
    staff: User, member: User, organization: Organization
) -> None:
    url = f"/api/notification/organizations/{organization.pk}/notifications/"
    client = client_of(member)

    assert set_active(staff, f"{ORGANIZATIONS}{organization.pk}/", False) == 200

    response = client.get(url)
    assert (response.status_code, response.json()["code"]) == (403, "access.organization_blocked")


def test_administrator_cannot_block_own_account(staff: User) -> None:
    assert set_active(staff, f"{USERS}{staff.pk}/", False) == 409

    staff.refresh_from_db()
    assert staff.is_active


def test_only_a_superuser_can_block_a_superuser(staff: User) -> None:
    target = make_user("root@example.com", is_superuser=True)
    url = f"{USERS}{target.pk}/"

    response = client_of(staff).patch(url, {"is_active": False}, format="json")

    assert (response.status_code, response.json()["code"]) == (403, "administration.cannot_change_superuser")
    target.refresh_from_db()
    assert target.is_active
    assert set_active(make_user("other@example.com", is_superuser=True), url, False) == 200


@pytest.mark.parametrize("url", [f"{ORGANIZATIONS}999/", f"{USERS}999/"])
def test_unknown_id_is_not_found(staff: User, url: str) -> None:
    assert set_active(staff, url, False) == 404


def test_patch_needs_a_json_body_with_is_active(staff: User, member: User) -> None:
    client = client_of(staff)

    assert client.patch(f"{USERS}{member.pk}/", {}, format="json").status_code == 400
    assert client.patch(f"{USERS}{member.pk}/", {}, format="multipart").status_code == 415
    member.refresh_from_db()
    assert member.is_active


def test_staff_creates_an_organization(staff: User, member: User) -> None:
    body = {"name": "Acme", "timezone": "Europe/Warsaw", "currency": "PLN"}

    assert client_of(member).post("/api/organization/", body, format="json").status_code == 403
    assert client_of(staff).post("/api/organization/", body, format="json").status_code == 201
