from datetime import date
from decimal import Decimal

import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.response import Response
from rest_framework.test import APIRequestFactory, force_authenticate

from app.finance.adapter.inbound.django.funding_view import (
    FundingDetailsView,
    OrganizationFundingsView,
)
from app.finance.core.domain.entities.funding import Funding
from app.finance.core.domain.enums.funding_type import FundingType
from app.finance.core.domain.exceptions import (
    FundingInUseError,
    FundingNotFoundError,
    InvalidFundingNameError,
)
from app.finance.core.ports.api.commands.create_funding_command import CreateFundingCommand
from app.finance.core.ports.api.commands.delete_funding_command import DeleteFundingCommand
from app.finance.core.ports.api.commands.update_funding_command import UpdateFundingCommand
from app.finance.core.ports.api.queries.get_funding_query import GetFundingQuery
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


class CreateFundingFake:
    def __init__(self, funding: Funding | None = None, error: Exception | None = None) -> None:
        self.funding = funding
        self.error = error
        self.command: CreateFundingCommand | None = None
        self.actor: Actor | None = None

    def execute(self, actor: Actor, command: CreateFundingCommand) -> Funding:
        self.actor = actor
        self.command = command
        if self.error is not None:
            raise self.error
        assert self.funding is not None
        return self.funding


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


def _post(
    body: dict[str, object],
    user: AuthenticatedUser | None,
    fake: CreateFundingFake,
) -> Response:
    view = OrganizationFundingsView.as_view(create_funding=fake)
    request = APIRequestFactory().post("/api/finance/organizations/4/fundings/", body, format="json")
    if user is not None:
        force_authenticate(request, user=user)
    response = view(request, organization_id=4)
    assert isinstance(response, Response)
    return response


def test_creates_funding() -> None:
    fake = CreateFundingFake(_page().items[0])

    response = _post(
        {
            "name": "Culture grant",
            "type": "grant",
            "amount_total": "30000.50",
            "currency": "EUR",
            "funder": "Ministry",
            "program": "Culture 2026",
            "agreement_number": "MK/1",
            "start_date": "2026-01-01",
            "end_date": None,
            "reporting_deadline": "2027-01-31",
            "description": "Opis",
        },
        AuthenticatedUser(),
        fake,
    )

    assert response.status_code == status.HTTP_201_CREATED
    assert response.data["id"] == 8
    assert response.data["amount_total"] == "30000.50"
    assert fake.actor == Actor(user_id=4, is_superuser=False)
    assert fake.command == CreateFundingCommand(
        organization_id=4,
        name="Culture grant",
        amount_total=Decimal("30000.50"),
        type=FundingType.GRANT,
        currency="EUR",
        funder="Ministry",
        program="Culture 2026",
        agreement_number="MK/1",
        start_date=date(2026, 1, 1),
        end_date=None,
        reporting_deadline=date(2027, 1, 31),
        description="Opis",
    )


def test_create_fills_defaults_for_missing_fields() -> None:
    fake = CreateFundingFake(_page().items[0])

    _post({"name": "Own funds", "amount_total": "100"}, AuthenticatedUser(), fake)

    assert fake.command == CreateFundingCommand(
        organization_id=4,
        name="Own funds",
        amount_total=Decimal("100"),
    )


@pytest.mark.parametrize(
    "body",
    [
        {"amount_total": "100"},
        {"name": "Grant"},
        {"name": "Grant", "amount_total": "abc"},
        {"name": "Grant", "amount_total": "1.234"},
        {"name": "Grant", "amount_total": "100", "type": "loan"},
        {"name": "Grant", "amount_total": "100", "start_date": "01-02-2026"},
    ],
)
def test_create_rejects_malformed_body(body: dict[str, object]) -> None:
    fake = CreateFundingFake(_page().items[0])

    response = _post(body, AuthenticatedUser(), fake)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert fake.command is None


def test_create_returns_domain_error_code() -> None:
    fake = CreateFundingFake(error=InvalidFundingNameError("a" * 201, "too long"))

    response = _post({"name": "a" * 201, "amount_total": "100"}, AuthenticatedUser(), fake)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.data["code"] == "finance.invalid_funding_name"


def test_create_requires_authentication() -> None:
    fake = CreateFundingFake(_page().items[0])

    response = _post({"name": "Grant", "amount_total": "100"}, None, fake)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert fake.command is None


class GetFundingFake:
    def __init__(self, funding: Funding | None) -> None:
        self.funding = funding
        self.query: GetFundingQuery | None = None
        self.actor: Actor | None = None

    def execute(self, actor: Actor, query: GetFundingQuery) -> Funding:
        self.actor = actor
        self.query = query
        if self.funding is None:
            raise FundingNotFoundError(query.funding_id)
        return self.funding


def _get_details(user: AuthenticatedUser | None, fake: GetFundingFake) -> Response:
    view = FundingDetailsView.as_view(get_funding=fake)
    request = APIRequestFactory().get("/api/finance/organizations/4/fundings/8/")
    if user is not None:
        force_authenticate(request, user=user)
    response = view(request, organization_id=4, funding_id=8)
    assert isinstance(response, Response)
    return response


def test_details_url_is_mounted_under_finance() -> None:
    url = reverse("get-funding-details", kwargs={"organization_id": 4, "funding_id": 8})

    assert url == "/api/finance/organizations/4/fundings/8/"


def test_returns_funding_details() -> None:
    fake = GetFundingFake(_page().items[0])

    response = _get_details(AuthenticatedUser(), fake)

    assert response.status_code == status.HTTP_200_OK
    assert response.data["id"] == 8
    assert response.data["name"] == "Culture grant"
    assert response.data["amount_total"] == "30000.50"
    assert fake.actor == Actor(user_id=4, is_superuser=False)
    assert fake.query == GetFundingQuery(organization_id=4, funding_id=8)


def test_details_of_missing_funding_is_not_found() -> None:
    response = _get_details(AuthenticatedUser(), GetFundingFake(None))

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.data["code"] == "finance.funding_not_found"


def test_details_require_authentication() -> None:
    fake = GetFundingFake(_page().items[0])

    response = _get_details(None, fake)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert fake.query is None


class UpdateFundingFake:
    def __init__(self, funding: Funding) -> None:
        self.funding = funding
        self.command: UpdateFundingCommand | None = None
        self.actor: Actor | None = None

    def execute(self, actor: Actor, command: UpdateFundingCommand) -> Funding:
        self.actor = actor
        self.command = command
        return self.funding


def _patch(body: dict[str, object], user: AuthenticatedUser | None, fake: UpdateFundingFake) -> Response:
    view = FundingDetailsView.as_view(update_funding=fake)
    request = APIRequestFactory().patch("/api/finance/organizations/4/fundings/8/", body, format="json")
    if user is not None:
        force_authenticate(request, user=user)
    response = view(request, organization_id=4, funding_id=8)
    assert isinstance(response, Response)
    return response


def test_updates_only_sent_fields() -> None:
    fake = UpdateFundingFake(_page().items[0])

    response = _patch(
        {"name": "Renamed", "type": "donation", "amount_total": "100.10", "end_date": None},
        AuthenticatedUser(),
        fake,
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.data["id"] == 8
    assert fake.actor == Actor(user_id=4, is_superuser=False)
    assert fake.command == UpdateFundingCommand(
        organization_id=4,
        funding_id=8,
        name="Renamed",
        type=FundingType.DONATION,
        amount_total=Decimal("100.10"),
        end_date=None,
    )


@pytest.mark.parametrize(
    "body",
    [
        {},
        {"amount_total": "abc"},
        {"type": "loan"},
        {"name": None},
        {"start_date": "01-02-2026"},
    ],
)
def test_update_rejects_malformed_body(body: dict[str, object]) -> None:
    fake = UpdateFundingFake(_page().items[0])

    response = _patch(body, AuthenticatedUser(), fake)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert fake.command is None


def test_update_ignores_organization_in_body() -> None:
    fake = UpdateFundingFake(_page().items[0])

    _patch({"name": "Renamed", "organization_id": 9}, AuthenticatedUser(), fake)

    assert fake.command == UpdateFundingCommand(organization_id=4, funding_id=8, name="Renamed")


def test_update_requires_authentication() -> None:
    fake = UpdateFundingFake(_page().items[0])

    response = _patch({"name": "Renamed"}, None, fake)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert fake.command is None


class DeleteFundingFake:
    def __init__(self, error: Exception | None = None) -> None:
        self.error = error
        self.command: DeleteFundingCommand | None = None
        self.actor: Actor | None = None

    def execute(self, actor: Actor, command: DeleteFundingCommand) -> None:
        self.actor = actor
        self.command = command
        if self.error is not None:
            raise self.error


def _delete(user: AuthenticatedUser | None, fake: DeleteFundingFake) -> Response:
    view = FundingDetailsView.as_view(delete_funding=fake)
    request = APIRequestFactory().delete("/api/finance/organizations/4/fundings/8/")
    if user is not None:
        force_authenticate(request, user=user)
    response = view(request, organization_id=4, funding_id=8)
    assert isinstance(response, Response)
    return response


def test_deletes_funding() -> None:
    fake = DeleteFundingFake()

    response = _delete(AuthenticatedUser(), fake)

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert response.data is None
    assert fake.actor == Actor(user_id=4, is_superuser=False)
    assert fake.command == DeleteFundingCommand(organization_id=4, funding_id=8)


@pytest.mark.parametrize(
    ("error", "status_code", "code"),
    [
        (FundingInUseError(8), status.HTTP_409_CONFLICT, "finance.funding_in_use"),
        (FundingNotFoundError(8), status.HTTP_404_NOT_FOUND, "finance.funding_not_found"),
    ],
)
def test_delete_returns_domain_error(error: Exception, status_code: int, code: str) -> None:
    response = _delete(AuthenticatedUser(), DeleteFundingFake(error))

    assert response.status_code == status_code
    assert response.data["code"] == code


def test_delete_requires_authentication() -> None:
    fake = DeleteFundingFake()

    response = _delete(None, fake)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert fake.command is None
