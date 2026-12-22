from datetime import date
from decimal import Decimal

import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.response import Response
from rest_framework.test import APIRequestFactory, force_authenticate

from app.finance.adapter.inbound.django.funding_view import OrganizationFundingsView
from app.finance.core.domain.entities.funding import Funding
from app.finance.core.domain.enums.funding_type import FundingType
from app.finance.core.ports.api.queries.get_organization_funding_list_query import (
    GetOrganizationFundingListQuery,
)
from app.shared.core.domain.constants import PAGE_SIZE_DEFAULT
from app.shared.core.domain.entity_list_page import EntityListPage
from app.shared.core.ports.api.actor import Actor


class AuthenticatedUser:
    is_authenticated = True
    pk = 4
    is_superuser = False


class ListFundingsFake:
    def __init__(self, page: EntityListPage[Funding]) -> None:
        self.page = page
        self.query: GetOrganizationFundingListQuery | None = None
        self.actor: Actor | None = None

    def execute(self, actor: Actor, query: GetOrganizationFundingListQuery) -> EntityListPage[Funding]:
        self.actor = actor
        self.query = query
        return self.page


def _page() -> EntityListPage[Funding]:
    return EntityListPage[Funding](
        items=(
            Funding(
                id=8,
                organization_id=4,
                type=FundingType.GRANT,
                name="Culture grant",
                amount_total=Decimal("30000.50"),
                currency="EUR",
                funder="Ministry",
                program="Culture 2026",
                agreement_number="MK/1",
                start_date=date(2026, 1, 1),
                end_date=None,
                reporting_deadline=date(2027, 1, 31),
                description="Opis",
            ),
        ),
        total=3,
    )


def _get(
    query: dict[str, str],
    user: AuthenticatedUser | None,
    page: EntityListPage[Funding],
) -> tuple[Response, ListFundingsFake]:
    fake = ListFundingsFake(page)
    view = OrganizationFundingsView.as_view(get_organization_funding_list=fake)
    request = APIRequestFactory().get("/api/finance/organizations/4/fundings/", query)
    if user is not None:
        force_authenticate(request, user=user)
    response = view(request, organization_id=4)
    assert isinstance(response, Response)
    return response, fake


def test_url_is_mounted_under_finance() -> None:
    url = reverse("get-organization-fundings-list", kwargs={"organization_id": 4})

    assert url == "/api/finance/organizations/4/fundings/"


def test_returns_page_with_limit_and_offset() -> None:
    response, fake = _get({"limit": "2", "offset": "1"}, AuthenticatedUser(), _page())

    assert response.status_code == status.HTTP_200_OK
    assert response.data == {
        "items": [
            {
                "id": 8,
                "organization_id": 4,
                "type": "grant",
                "name": "Culture grant",
                "funder": "Ministry",
                "program": "Culture 2026",
                "agreement_number": "MK/1",
                "amount_total": "30000.50",
                "currency": "EUR",
                "start_date": "2026-01-01",
                "end_date": None,
                "reporting_deadline": "2027-01-31",
                "description": "Opis",
            }
        ],
        "total": 3,
        "offset": 1,
        "limit": 2,
    }
    assert fake.actor == Actor(user_id=4, is_superuser=False)
    assert fake.query == GetOrganizationFundingListQuery(organization_id=4, limit=2, offset=1)


def test_uses_default_page_when_query_is_empty() -> None:
    _response, fake = _get({}, AuthenticatedUser(), EntityListPage[Funding](items=(), total=0))

    assert fake.query == GetOrganizationFundingListQuery(
        organization_id=4,
        limit=PAGE_SIZE_DEFAULT,
        offset=0,
    )


@pytest.mark.parametrize(("name", "value"), [("limit", "0"), ("limit", "101"), ("offset", "-1")])
def test_rejects_page_outside_bounds(name: str, value: str) -> None:
    response, fake = _get({name: value}, AuthenticatedUser(), _page())

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert fake.query is None


def test_requires_authentication() -> None:
    response, fake = _get({}, None, _page())

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert fake.query is None
