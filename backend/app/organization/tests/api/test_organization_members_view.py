from datetime import UTC, datetime

import pytest
from rest_framework import status
from rest_framework.response import Response
from rest_framework.test import APIRequestFactory, force_authenticate

from app.organization.adapter.inbound.django.organization_members_view import (
    OrganizationMembersView,
)
from app.organization.core.domain.entities.organization_member import OrganizationMember
from app.organization.core.domain.enums.member_status import MemberStatus
from app.organization.core.domain.member_list import MemberListItem
from app.organization.core.ports.api.queries.get_organization_member_list_query import (
    GetOrganizationMemberListQuery,
)
from app.shared.core.domain.constants import PAGE_SIZE_DEFAULT, SEARCH_MAX_LENGTH
from app.shared.core.domain.entity_list_page import EntityListPage
from app.shared.core.domain.value_objects.email import Email
from app.shared.core.ports.api.actor import Actor

URL = "/api/organization/4/members/"


class AuthenticatedUser:
    is_authenticated = True
    pk = 7
    is_superuser = False


ITEM = MemberListItem(
    member=OrganizationMember(
        id=2,
        user_id=9,
        organization_id=4,
        status=MemberStatus.ACTIVE,
        email=Email("jan@acme.pl"),
        job_title="Analityk",
        joined_at=datetime(2026, 3, 1, tzinfo=UTC),
    ),
    first_name="Jan",
    last_name="Nowak",
    account_email="jan@example.com",
)


class GetMemberListFake:
    def __init__(self) -> None:
        self.actor: Actor | None = None
        self.query: GetOrganizationMemberListQuery | None = None

    def execute(self, actor: Actor, query: GetOrganizationMemberListQuery) -> EntityListPage[MemberListItem]:
        self.actor = actor
        self.query = query
        return EntityListPage(items=(ITEM,), total=5)


def _get(params: dict[str, str], authenticated: bool = True) -> tuple[Response, GetMemberListFake]:
    fake = GetMemberListFake()
    view = OrganizationMembersView.as_view(get_organization_member_list=fake)
    request = APIRequestFactory().get(URL, params)
    if authenticated:
        force_authenticate(request, user=AuthenticatedUser())
    response = view(request, organization_id=4)
    assert isinstance(response, Response)
    return response, fake


def test_returns_the_page_with_both_emails() -> None:
    response, fake = _get({"search": "nowak", "status": "active", "limit": "2", "offset": "1"})
    assert response.status_code == status.HTTP_200_OK
    assert response.data == {
        "items": [
            {
                "id": 2,
                "user_id": 9,
                "first_name": "Jan",
                "last_name": "Nowak",
                "email": "jan@acme.pl",
                "account_email": "jan@example.com",
                "phone": None,
                "job_title": "Analityk",
                "avatar_url": None,
                "status": "active",
                "joined_at": "2026-03-01T00:00:00+00:00",
            }
        ],
        "total": 5,
        "offset": 1,
        "limit": 2,
    }
    assert fake.actor == Actor(user_id=7, is_superuser=False)
    assert fake.query == GetOrganizationMemberListQuery(
        organization_id=4, search="nowak", status=MemberStatus.ACTIVE, limit=2, offset=1
    )


def test_uses_defaults_and_ignores_a_blank_search() -> None:
    _, fake = _get({"search": ""})
    assert fake.query == GetOrganizationMemberListQuery(organization_id=4, limit=PAGE_SIZE_DEFAULT, offset=0)


@pytest.mark.parametrize(
    "params",
    [
        {"status": "unknown"},
        {"limit": "0"},
        {"limit": "101"},
        {"offset": "-1"},
        {"search": "a" * (SEARCH_MAX_LENGTH + 1)},
    ],
)
def test_rejects_invalid_params(params: dict[str, str]) -> None:
    response, fake = _get(params)
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert fake.query is None


def test_requires_authentication() -> None:
    response, fake = _get({}, authenticated=False)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert fake.query is None
