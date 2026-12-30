from collections.abc import Callable
from datetime import date
from decimal import Decimal

import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.response import Response

from app.finance.adapter.inbound.django.funding_view import FundingDetailsView, OrganizationFundingsView
from app.finance.core.domain.entities.funding import Funding
from app.finance.core.domain.enums.funding_skip_reason import FundingSkipReason
from app.finance.core.domain.enums.funding_type import FundingType
from app.finance.core.domain.exceptions import (
    FundingInUseError,
    FundingNotFoundError,
    InvalidFundingNameError,
)
from app.finance.core.domain.funding_bulk_results import (
    DeleteFundingsResult,
    SkippedFunding,
    UpdateFundingsResult,
)
from app.finance.core.ports.api.commands.create_funding_command import CreateFundingCommand
from app.finance.core.ports.api.commands.delete_fundings_command import DeleteFundingsCommand
from app.finance.core.ports.api.commands.update_funding_command import UpdateFundingCommand
from app.finance.core.ports.api.commands.update_fundings_command import UpdateFundingsCommand
from app.finance.core.ports.api.queries.get_funding_query import GetFundingQuery
from app.finance.core.ports.api.queries.get_organization_funding_list_query import (
    GetOrganizationFundingListQuery,
)
from app.finance.tests.api.support import FUNDING_URL, ORGANIZATION_FUNDINGS_URL, UseCaseFake
from app.shared.core.domain.constants import BULK_IDS_MAX, PAGE_SIZE_DEFAULT
from app.shared.core.domain.entity_list_page import EntityListPage
from app.shared.core.ports.api.actor import Actor

CallView = Callable[..., Response]
Send = Callable[..., Response]

LOGGED_IN_ACTOR = Actor(user_id=4, is_superuser=False)


@pytest.fixture
def funding(make_funding: Callable[..., Funding]) -> Funding:
    return make_funding(
        amount_total=Decimal("30000.50"),
        currency="EUR",
        funder="Ministry",
        program="Culture 2026",
        agreement_number="MK/1",
        start_date=date(2026, 1, 1),
        reporting_deadline=date(2027, 1, 31),
        description="Opis",
    )


@pytest.fixture
def funding_payload() -> dict[str, object]:
    return {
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


@pytest.fixture
def send_to_collection(call_view: CallView, use_case: UseCaseFake) -> Callable[..., Send]:
    """Binds the fake to one port of the collection view and returns a sender for one HTTP method."""

    def bind(port: str, method: str) -> Send:
        view = OrganizationFundingsView.as_view(**{port: use_case})

        def send(
            query: str = "", body: dict[str, object] | None = None, authenticated: bool = True
        ) -> Response:
            url = ORGANIZATION_FUNDINGS_URL + query
            return call_view(view, method, url, body=body, authenticated=authenticated, organization_id=4)

        return send

    return bind


@pytest.fixture
def send_to_details(call_view: CallView, use_case: UseCaseFake) -> Callable[..., Send]:
    def bind(port: str, method: str) -> Send:
        view = FundingDetailsView.as_view(**{port: use_case})

        def send(body: dict[str, object] | None = None, authenticated: bool = True) -> Response:
            return call_view(
                view,
                method,
                FUNDING_URL,
                body=body,
                authenticated=authenticated,
                organization_id=4,
                funding_id=8,
            )

        return send

    return bind


@pytest.mark.parametrize(
    ("name", "kwargs", "url"),
    [
        ("get-organization-fundings-list", {"organization_id": 4}, ORGANIZATION_FUNDINGS_URL),
        ("get-funding-details", {"organization_id": 4, "funding_id": 8}, FUNDING_URL),
    ],
)
def test_urls_are_mounted_under_finance(name: str, kwargs: dict[str, int], url: str) -> None:
    assert reverse(name, kwargs=kwargs) == url


# --- GET list


@pytest.fixture
def get_list(send_to_collection: Callable[..., Send], use_case: UseCaseFake, funding: Funding) -> Send:
    use_case.result = EntityListPage[Funding](items=(funding,), total=3)
    return send_to_collection("get_organization_funding_list", "get")


def test_returns_page_with_limit_and_offset(
    get_list: Send, use_case: UseCaseFake, funding_payload: dict[str, object]
) -> None:
    response = get_list("?limit=2&offset=1")

    assert response.status_code == status.HTTP_200_OK
    assert response.data == {"items": [funding_payload], "total": 3, "offset": 1, "limit": 2}
    assert use_case.actor == LOGGED_IN_ACTOR
    assert use_case.argument == GetOrganizationFundingListQuery(organization_id=4, limit=2, offset=1)


def test_uses_default_page_when_query_is_empty(get_list: Send, use_case: UseCaseFake) -> None:
    get_list()

    assert use_case.argument == GetOrganizationFundingListQuery(
        organization_id=4, limit=PAGE_SIZE_DEFAULT, offset=0
    )


@pytest.mark.parametrize("query", ["?limit=0", "?limit=101", "?offset=-1"])
def test_list_rejects_page_outside_bounds(get_list: Send, use_case: UseCaseFake, query: str) -> None:
    response = get_list(query)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert use_case.argument is None


def test_list_requires_authentication(get_list: Send, use_case: UseCaseFake) -> None:
    response = get_list(authenticated=False)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert use_case.argument is None


# --- POST


@pytest.fixture
def create(send_to_collection: Callable[..., Send], use_case: UseCaseFake, funding: Funding) -> Send:
    use_case.result = funding
    return send_to_collection("create_funding", "post")


def test_creates_funding(create: Send, use_case: UseCaseFake, funding_payload: dict[str, object]) -> None:
    response = create(
        body={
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
        }
    )

    assert response.status_code == status.HTTP_201_CREATED
    assert response.data == funding_payload
    assert use_case.actor == LOGGED_IN_ACTOR
    assert use_case.argument == CreateFundingCommand(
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


def test_create_fills_defaults_for_missing_fields(create: Send, use_case: UseCaseFake) -> None:
    create(body={"name": "Own funds", "amount_total": "100"})

    assert use_case.argument == CreateFundingCommand(
        organization_id=4, name="Own funds", amount_total=Decimal("100")
    )


@pytest.mark.parametrize(
    "body",
    [
        {"amount_total": "100"},
        {"name": "Grant"},
        {"name": "Grant", "amount_total": "abc"},
        {"name": "Grant", "amount_total": "100", "type": "loan"},
        {"name": "Grant", "amount_total": "100", "start_date": "01-02-2026"},
    ],
    ids=[
        "no-name",
        "no-amount",
        "amount-not-a-number",
        "unknown-type",
        "wrong-date-format",
    ],
)
def test_create_rejects_malformed_body(create: Send, use_case: UseCaseFake, body: dict[str, object]) -> None:
    response = create(body=body)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert use_case.argument is None


@pytest.mark.parametrize(
    "body",
    [
        {"name": "", "amount_total": "100"},
        {"name": "Grant", "amount_total": "100", "currency": ""},
        {"name": "Grant", "amount_total": "1.234"},
    ],
    ids=["blank-name", "blank-currency", "three-decimals"],
)
def test_create_leaves_value_rules_to_the_entity(
    create: Send, use_case: UseCaseFake, body: dict[str, object]
) -> None:
    create(body=body)

    assert use_case.argument is not None


def test_create_returns_domain_error_code(create: Send, use_case: UseCaseFake) -> None:
    use_case.error = InvalidFundingNameError("a" * 201, "too long")

    response = create(body={"name": "a" * 201, "amount_total": "100"})

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.data["code"] == "finance.invalid_funding_name"


def test_create_requires_authentication(create: Send, use_case: UseCaseFake) -> None:
    response = create(body={"name": "Grant", "amount_total": "100"}, authenticated=False)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert use_case.argument is None


# --- PATCH several


@pytest.fixture
def update_many(send_to_collection: Callable[..., Send], use_case: UseCaseFake) -> Send:
    use_case.result = UpdateFundingsResult(updated_funding_ids=(), skipped=())
    return send_to_collection("update_fundings", "patch")


def test_updates_selected_fundings_and_reports_skipped(update_many: Send, use_case: UseCaseFake) -> None:
    use_case.result = UpdateFundingsResult(
        updated_funding_ids=(3, 8),
        skipped=(SkippedFunding(5, FundingSkipReason.INVALID_FUNDING_DATES),),
    )

    response = update_many(
        body={"funding_ids": [3, 5, 8], "type": "grant", "end_date": "2026-06-30", "reporting_deadline": None}
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.data == {
        "updated_funding_ids": [3, 8],
        "skipped": [{"funding_id": 5, "reason": "invalid_funding_dates"}],
    }
    assert use_case.actor == LOGGED_IN_ACTOR
    assert use_case.argument == UpdateFundingsCommand(
        organization_id=4,
        funding_ids=(3, 5, 8),
        type=FundingType.GRANT,
        end_date=date(2026, 6, 30),
        reporting_deadline=None,
    )


@pytest.mark.parametrize(
    "body",
    [
        {"funding_ids": [3]},
        {"type": "grant"},
        {"funding_ids": [], "type": "grant"},
        {"funding_ids": [0], "type": "grant"},
        {"funding_ids": list(range(1, BULK_IDS_MAX + 2)), "type": "grant"},
        {"funding_ids": [3], "type": "loan"},
    ],
    ids=["no-change", "no-ids", "empty-ids", "zero-id", "too-many-ids", "unknown-type"],
)
def test_update_many_rejects_malformed_body(
    update_many: Send, use_case: UseCaseFake, body: dict[str, object]
) -> None:
    response = update_many(body=body)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert use_case.argument is None


def test_update_many_ignores_fields_that_differ_per_funding(update_many: Send, use_case: UseCaseFake) -> None:
    update_many(body={"funding_ids": [3], "program": "New", "name": "Same name", "amount_total": "1.00"})

    assert use_case.argument == UpdateFundingsCommand(organization_id=4, funding_ids=(3,), program="New")


def test_update_many_requires_authentication(update_many: Send, use_case: UseCaseFake) -> None:
    response = update_many(body={"funding_ids": [3], "program": "New"}, authenticated=False)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert use_case.argument is None


# --- DELETE several


@pytest.fixture
def delete_many(send_to_collection: Callable[..., Send], use_case: UseCaseFake) -> Send:
    use_case.result = DeleteFundingsResult(deleted_funding_ids=(), skipped=())
    return send_to_collection("delete_fundings", "delete")


def test_deletes_selected_fundings_and_reports_skipped(delete_many: Send, use_case: UseCaseFake) -> None:
    use_case.result = DeleteFundingsResult(
        deleted_funding_ids=(3, 8),
        skipped=(SkippedFunding(5, FundingSkipReason.FUNDING_IN_USE),),
    )

    response = delete_many("?funding_ids=3,5,8")

    assert response.status_code == status.HTTP_200_OK
    assert response.data == {
        "deleted_funding_ids": [3, 8],
        "skipped": [{"funding_id": 5, "reason": "funding_in_use"}],
    }
    assert use_case.actor == LOGGED_IN_ACTOR
    assert use_case.argument == DeleteFundingsCommand(organization_id=4, funding_ids=(3, 5, 8))


def test_deletes_a_single_funding(delete_many: Send, use_case: UseCaseFake) -> None:
    response = delete_many("?funding_ids=8")

    assert response.status_code == status.HTTP_200_OK
    assert use_case.argument == DeleteFundingsCommand(organization_id=4, funding_ids=(8,))


@pytest.mark.parametrize(
    "query",
    [
        "",
        "?funding_ids=",
        "?funding_ids=a,2",
        "?funding_ids=0",
        "?funding_ids=-1",
        "?funding_ids=" + ",".join(["1"] * (BULK_IDS_MAX + 1)),
    ],
    ids=["no-ids", "empty-ids", "not-a-number", "zero-id", "negative-id", "too-many-ids"],
)
def test_delete_rejects_malformed_ids(delete_many: Send, use_case: UseCaseFake, query: str) -> None:
    response = delete_many(query)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert use_case.argument is None


def test_delete_race_with_an_attachment_is_a_conflict(delete_many: Send, use_case: UseCaseFake) -> None:
    use_case.error = FundingInUseError()

    response = delete_many("?funding_ids=8")

    assert response.status_code == status.HTTP_409_CONFLICT
    assert response.data["code"] == "finance.funding_in_use"


def test_delete_requires_authentication(delete_many: Send, use_case: UseCaseFake) -> None:
    response = delete_many("?funding_ids=8", authenticated=False)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert use_case.argument is None


# --- GET details


@pytest.fixture
def get_details(send_to_details: Callable[..., Send], use_case: UseCaseFake, funding: Funding) -> Send:
    use_case.result = funding
    return send_to_details("get_funding", "get")


def test_returns_funding_details(
    get_details: Send, use_case: UseCaseFake, funding_payload: dict[str, object]
) -> None:
    response = get_details()

    assert response.status_code == status.HTTP_200_OK
    assert response.data == funding_payload
    assert use_case.actor == LOGGED_IN_ACTOR
    assert use_case.argument == GetFundingQuery(organization_id=4, funding_id=8)


def test_details_of_missing_funding_is_not_found(get_details: Send, use_case: UseCaseFake) -> None:
    use_case.error = FundingNotFoundError(8)

    response = get_details()

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.data["code"] == "finance.funding_not_found"


def test_details_require_authentication(get_details: Send, use_case: UseCaseFake) -> None:
    response = get_details(authenticated=False)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert use_case.argument is None


# --- PATCH one


@pytest.fixture
def update(send_to_details: Callable[..., Send], use_case: UseCaseFake, funding: Funding) -> Send:
    use_case.result = funding
    return send_to_details("update_funding", "patch")


def test_updates_only_sent_fields(update: Send, use_case: UseCaseFake) -> None:
    response = update(
        body={"name": "Renamed", "type": "donation", "amount_total": "100.10", "end_date": None}
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.data["id"] == 8
    assert use_case.actor == LOGGED_IN_ACTOR
    assert use_case.argument == UpdateFundingCommand(
        organization_id=4,
        funding_id=8,
        name="Renamed",
        type=FundingType.DONATION,
        amount_total=Decimal("100.10"),
        end_date=None,
    )


@pytest.mark.parametrize(
    "body",
    [{}, {"amount_total": "abc"}, {"type": "loan"}, {"name": None}, {"start_date": "01-02-2026"}],
    ids=["empty", "amount-not-a-number", "unknown-type", "null-name", "wrong-date-format"],
)
def test_update_rejects_malformed_body(update: Send, use_case: UseCaseFake, body: dict[str, object]) -> None:
    response = update(body=body)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert use_case.argument is None


def test_update_ignores_organization_in_body(update: Send, use_case: UseCaseFake) -> None:
    update(body={"name": "Renamed", "organization_id": 9})

    assert use_case.argument == UpdateFundingCommand(organization_id=4, funding_id=8, name="Renamed")


def test_update_requires_authentication(update: Send, use_case: UseCaseFake) -> None:
    response = update(body={"name": "Renamed"}, authenticated=False)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert use_case.argument is None


def test_details_url_has_no_delete(send_to_details: Callable[..., Send]) -> None:
    response = send_to_details("get_funding", "delete")()

    assert response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED
