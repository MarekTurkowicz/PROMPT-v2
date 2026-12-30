from collections.abc import Callable
from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from app.access.core.application.authorizer import Authorizer
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.access.core.domain.exceptions import AccessDeniedError
from app.finance.core.application.create_funding_use_case import CreateFundingUseCase
from app.finance.core.application.delete_fundings_use_case import DeleteFundingsUseCase
from app.finance.core.application.get_funding_use_case import GetFundingUseCase
from app.finance.core.application.get_organization_funding_list_use_case import (
    GetOrganizationFundingListUseCase,
)
from app.finance.core.application.update_funding_use_case import UpdateFundingUseCase
from app.finance.core.application.update_fundings_use_case import UpdateFundingsUseCase
from app.finance.core.domain.entities.funding import Funding
from app.finance.core.domain.enums.funding_skip_reason import FundingSkipReason
from app.finance.core.domain.enums.funding_type import FundingType
from app.finance.core.domain.exceptions import (
    FundingNotFoundError,
    InvalidFundingDatesError,
    InvalidFundingFunderError,
    InvalidFundingNameError,
    InvalidFundingProgramError,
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
from app.finance.tests.fakes import CREATED_FUNDING_ID, FundingRepositoryFake, OrganizationRepositoryFake
from app.organization.core.domain.entities.organization import Organization
from app.organization.core.domain.exceptions import OrganizationNotFoundError
from app.shared.core.domain.entity_list_page import EntityListPage
from app.shared.core.ports.api.actor import Actor

MakeFunding = Callable[..., Funding]

ALL_FUNDING_PERMISSIONS = frozenset(
    {
        PermissionEnum.GET_FUNDING_LIST,
        PermissionEnum.CREATE_FUNDING,
        PermissionEnum.GET_FUNDING,
        PermissionEnum.UPDATE_FUNDING,
        PermissionEnum.UPDATE_FUNDINGS,
        PermissionEnum.DELETE_FUNDINGS,
    }
)


def without(permission: PermissionEnum) -> frozenset[PermissionEnum]:
    return ALL_FUNDING_PERMISSIONS - {permission}


@pytest.fixture
def permissions() -> frozenset[PermissionEnum]:
    return ALL_FUNDING_PERMISSIONS


@pytest.fixture
def stored(funding_repository: FundingRepositoryFake, funding: Funding) -> Funding:
    funding_repository.add(funding)
    return funding


# --- GetOrganizationFundingList


@pytest.fixture
def get_list(
    organization_repository: OrganizationRepositoryFake,
    funding_repository: FundingRepositoryFake,
    authorizer: Authorizer,
) -> GetOrganizationFundingListUseCase:
    return GetOrganizationFundingListUseCase(organization_repository, funding_repository, authorizer)


def test_list_returns_requested_page(
    get_list: GetOrganizationFundingListUseCase,
    funding_repository: FundingRepositoryFake,
    funding: Funding,
    actor: Actor,
) -> None:
    funding_repository.page = EntityListPage[Funding](items=(funding,), total=3)

    page = get_list.execute(actor, GetOrganizationFundingListQuery(organization_id=4, limit=2, offset=1))

    assert page == funding_repository.page
    assert funding_repository.page_calls == [(4, 2, 1)]


@pytest.mark.parametrize("permissions", [frozenset()])
def test_superuser_lists_without_permission(
    get_list: GetOrganizationFundingListUseCase, funding_repository: FundingRepositoryFake, superuser: Actor
) -> None:
    get_list.execute(superuser, GetOrganizationFundingListQuery(organization_id=4))

    assert len(funding_repository.page_calls) == 1


def test_list_of_missing_organization_is_not_found(
    get_list: GetOrganizationFundingListUseCase, funding_repository: FundingRepositoryFake, actor: Actor
) -> None:
    with pytest.raises(OrganizationNotFoundError):
        get_list.execute(actor, GetOrganizationFundingListQuery(organization_id=99))

    assert funding_repository.page_calls == []


@pytest.mark.parametrize("permissions", [without(PermissionEnum.GET_FUNDING_LIST)])
def test_list_without_permission_is_denied(
    get_list: GetOrganizationFundingListUseCase, funding_repository: FundingRepositoryFake, actor: Actor
) -> None:
    with pytest.raises(AccessDeniedError):
        get_list.execute(actor, GetOrganizationFundingListQuery(organization_id=4))

    assert funding_repository.page_calls == []


# --- CreateFunding


@pytest.fixture
def create(
    organization_repository: OrganizationRepositoryFake,
    funding_repository: FundingRepositoryFake,
    authorizer: Authorizer,
) -> CreateFundingUseCase:
    return CreateFundingUseCase(organization_repository, funding_repository, authorizer)


def test_creates_funding_in_the_organization(
    create: CreateFundingUseCase, funding_repository: FundingRepositoryFake, actor: Actor
) -> None:
    created = create.execute(
        actor,
        CreateFundingCommand(
            organization_id=4,
            name="  Culture grant  ",
            amount_total=Decimal("30000.00"),
            type=FundingType.GRANT,
            currency="EUR",
            funder="Ministry",
            program="Culture 2026",
            agreement_number="MK/1",
            start_date=date(2026, 1, 1),
            end_date=date(2026, 12, 31),
            reporting_deadline=date(2027, 1, 31),
            description="Opis",
        ),
    )

    assert created.id == CREATED_FUNDING_ID
    assert funding_repository.created == [
        Funding(
            id=None,
            organization_id=4,
            type=FundingType.GRANT,
            name="Culture grant",
            amount_total=Decimal("30000.00"),
            currency="EUR",
            funder="Ministry",
            program="Culture 2026",
            agreement_number="MK/1",
            start_date=date(2026, 1, 1),
            end_date=date(2026, 12, 31),
            reporting_deadline=date(2027, 1, 31),
            description="Opis",
        )
    ]


def test_create_uses_model_defaults(
    create: CreateFundingUseCase, funding_repository: FundingRepositoryFake, actor: Actor
) -> None:
    create.execute(
        actor, CreateFundingCommand(organization_id=4, name="Own funds", amount_total=Decimal("100"))
    )

    (created,) = funding_repository.created
    assert created.type is FundingType.INTERNAL
    assert created.currency == "PLN"


@pytest.mark.parametrize(
    ("requested", "organization_currency", "expected"),
    [(None, "EUR", "EUR"), ("USD", "EUR", "USD"), (None, None, "PLN")],
)
def test_create_takes_missing_currency_from_the_organization(
    create: CreateFundingUseCase,
    organization_repository: OrganizationRepositoryFake,
    funding_repository: FundingRepositoryFake,
    organization: Organization,
    actor: Actor,
    requested: str | None,
    organization_currency: str | None,
    expected: str,
) -> None:
    settings = replace(organization.settings, currency=organization_currency)
    organization_repository.organization = replace(organization, settings=settings)

    create.execute(
        actor,
        CreateFundingCommand(
            organization_id=4, name="Grant", amount_total=Decimal("100"), currency=requested
        ),
    )

    (created,) = funding_repository.created
    assert created.currency == expected


def test_create_in_missing_organization_is_not_found(
    create: CreateFundingUseCase, funding_repository: FundingRepositoryFake, actor: Actor
) -> None:
    with pytest.raises(OrganizationNotFoundError):
        create.execute(
            actor, CreateFundingCommand(organization_id=99, name="Grant", amount_total=Decimal("1"))
        )

    assert funding_repository.created == []


@pytest.mark.parametrize("permissions", [without(PermissionEnum.CREATE_FUNDING)])
def test_create_without_permission_is_denied(
    create: CreateFundingUseCase, funding_repository: FundingRepositoryFake, actor: Actor
) -> None:
    with pytest.raises(AccessDeniedError):
        create.execute(
            actor, CreateFundingCommand(organization_id=4, name="Grant", amount_total=Decimal("1"))
        )

    assert funding_repository.created == []


@pytest.mark.parametrize(
    ("command", "error_type"),
    [
        (
            CreateFundingCommand(organization_id=4, name="   ", amount_total=Decimal("1")),
            InvalidFundingNameError,
        ),
        (
            CreateFundingCommand(
                organization_id=4,
                name="Grant",
                amount_total=Decimal("1"),
                start_date=date(2026, 2, 1),
                end_date=date(2026, 1, 1),
            ),
            InvalidFundingDatesError,
        ),
    ],
    ids=["blank-name", "end-before-start"],
)
def test_create_rejects_invalid_funding_without_saving(
    create: CreateFundingUseCase,
    funding_repository: FundingRepositoryFake,
    actor: Actor,
    command: CreateFundingCommand,
    error_type: type[Exception],
) -> None:
    with pytest.raises(error_type):
        create.execute(actor, command)

    assert funding_repository.created == []


# --- GetFunding


@pytest.fixture
def get_one(funding_repository: FundingRepositoryFake, authorizer: Authorizer) -> GetFundingUseCase:
    return GetFundingUseCase(funding_repository, authorizer)


def test_gets_funding_of_the_organization(get_one: GetFundingUseCase, stored: Funding, actor: Actor) -> None:
    assert get_one.execute(actor, GetFundingQuery(organization_id=4, funding_id=8)) == stored


@pytest.mark.parametrize(
    ("overrides", "funding_id"),
    [({}, 9), ({"organization_id": 5}, 8), ({"organization_id": None}, 8)],
    ids=["missing", "other-organization", "without-organization"],
)
def test_get_hides_missing_or_foreign_funding(
    get_one: GetFundingUseCase,
    funding_repository: FundingRepositoryFake,
    make_funding: MakeFunding,
    actor: Actor,
    overrides: dict[str, object],
    funding_id: int,
) -> None:
    funding_repository.add(make_funding(**overrides))

    with pytest.raises(FundingNotFoundError) as error:
        get_one.execute(actor, GetFundingQuery(organization_id=4, funding_id=funding_id))

    assert error.value.code == "finance.funding_not_found"


@pytest.mark.parametrize("permissions", [without(PermissionEnum.GET_FUNDING)])
def test_get_without_permission_is_denied(get_one: GetFundingUseCase, stored: Funding, actor: Actor) -> None:
    with pytest.raises(AccessDeniedError):
        get_one.execute(actor, GetFundingQuery(organization_id=4, funding_id=8))


# --- UpdateFunding


@pytest.fixture
def update(funding_repository: FundingRepositoryFake, authorizer: Authorizer) -> UpdateFundingUseCase:
    return UpdateFundingUseCase(funding_repository, authorizer)


def test_updates_only_sent_fields(
    update: UpdateFundingUseCase,
    funding_repository: FundingRepositoryFake,
    make_funding: MakeFunding,
    actor: Actor,
) -> None:
    current = make_funding(funder="Ministry", start_date=date(2026, 1, 1), end_date=date(2026, 12, 31))
    funding_repository.add(current)

    updated = update.execute(
        actor,
        UpdateFundingCommand(
            organization_id=4,
            funding_id=8,
            name="  New name  ",
            amount_total=Decimal("45000.00"),
            end_date=None,
        ),
    )

    assert updated == replace(current, name="New name", amount_total=Decimal("45000.00"), end_date=None)
    assert funding_repository.updated == [updated]
    assert funding_repository.updated_fields == [("name", "amount_total", "end_date")]


def test_update_can_change_type_and_clear_dates(
    update: UpdateFundingUseCase,
    funding_repository: FundingRepositoryFake,
    make_funding: MakeFunding,
    actor: Actor,
) -> None:
    funding_repository.add(make_funding(reporting_deadline=date(2027, 1, 31)))

    update.execute(
        actor,
        UpdateFundingCommand(
            organization_id=4, funding_id=8, type=FundingType.SPONSORSHIP, reporting_deadline=None
        ),
    )

    (updated,) = funding_repository.updated
    assert updated.type is FundingType.SPONSORSHIP
    assert updated.reporting_deadline is None


def test_update_checks_new_values_against_current_ones(
    update: UpdateFundingUseCase,
    funding_repository: FundingRepositoryFake,
    make_funding: MakeFunding,
    actor: Actor,
) -> None:
    funding_repository.add(make_funding(start_date=date(2026, 6, 1)))

    with pytest.raises(InvalidFundingDatesError):
        update.execute(
            actor, UpdateFundingCommand(organization_id=4, funding_id=8, end_date=date(2026, 1, 1))
        )

    assert funding_repository.updated == []


@pytest.mark.parametrize("organization_id", [5, None], ids=["other-organization", "without-organization"])
def test_update_hides_foreign_funding(
    update: UpdateFundingUseCase,
    funding_repository: FundingRepositoryFake,
    make_funding: MakeFunding,
    actor: Actor,
    organization_id: int | None,
) -> None:
    funding_repository.add(make_funding(organization_id=organization_id))

    with pytest.raises(FundingNotFoundError):
        update.execute(actor, UpdateFundingCommand(organization_id=4, funding_id=8, name="New"))

    assert funding_repository.updated == []


def test_update_of_missing_funding_is_not_found(
    update: UpdateFundingUseCase, funding_repository: FundingRepositoryFake, actor: Actor
) -> None:
    with pytest.raises(FundingNotFoundError):
        update.execute(actor, UpdateFundingCommand(organization_id=4, funding_id=8, name="New"))

    assert funding_repository.updated == []


@pytest.mark.parametrize("permissions", [without(PermissionEnum.UPDATE_FUNDING)])
def test_update_without_permission_is_denied(
    update: UpdateFundingUseCase, funding_repository: FundingRepositoryFake, stored: Funding, actor: Actor
) -> None:
    with pytest.raises(AccessDeniedError):
        update.execute(actor, UpdateFundingCommand(organization_id=4, funding_id=8, name="New"))

    assert funding_repository.updated == []


# --- UpdateFundings


@pytest.fixture
def update_many(funding_repository: FundingRepositoryFake, authorizer: Authorizer) -> UpdateFundingsUseCase:
    return UpdateFundingsUseCase(funding_repository, authorizer)


def test_applies_the_same_change_to_selected_fundings(
    update_many: UpdateFundingsUseCase,
    funding_repository: FundingRepositoryFake,
    make_funding: MakeFunding,
    actor: Actor,
) -> None:
    first = make_funding(id=3, funder="Old")
    second = make_funding(id=8, program="Keep")
    funding_repository.add(first, second)

    result = update_many.execute(
        actor,
        UpdateFundingsCommand(
            organization_id=4,
            funding_ids=(8, 3),
            type=FundingType.DONATION,
            funder="Ministry",
            reporting_deadline=date(2027, 1, 31),
        ),
    )

    def changed(funding: Funding) -> Funding:
        return replace(
            funding, type=FundingType.DONATION, funder="Ministry", reporting_deadline=date(2027, 1, 31)
        )

    assert result == UpdateFundingsResult(updated_funding_ids=(8, 3), skipped=())
    assert funding_repository.updated_many == [(changed(second), changed(first))]
    assert funding_repository.updated_fields == [("type", "funder", "reporting_deadline")]


def test_update_many_skips_missing_foreign_and_invalid_dates(
    update_many: UpdateFundingsUseCase,
    funding_repository: FundingRepositoryFake,
    make_funding: MakeFunding,
    actor: Actor,
) -> None:
    valid = make_funding(id=3)
    funding_repository.add(
        valid,
        make_funding(id=5, start_date=date(2026, 9, 1)),
        make_funding(id=6, organization_id=9),
        make_funding(id=7, organization_id=None),
    )

    result = update_many.execute(
        actor,
        UpdateFundingsCommand(organization_id=4, funding_ids=(3, 5, 6, 7, 99), end_date=date(2026, 6, 30)),
    )

    assert result == UpdateFundingsResult(
        updated_funding_ids=(3,),
        skipped=(
            SkippedFunding(5, FundingSkipReason.INVALID_FUNDING_DATES),
            SkippedFunding(6, FundingSkipReason.FUNDING_NOT_FOUND),
            SkippedFunding(7, FundingSkipReason.FUNDING_NOT_FOUND),
            SkippedFunding(99, FundingSkipReason.FUNDING_NOT_FOUND),
        ),
    )
    assert funding_repository.updated_many == [(replace(valid, end_date=date(2026, 6, 30)),)]


def test_update_many_rejects_a_value_invalid_for_every_funding(
    update_many: UpdateFundingsUseCase,
    funding_repository: FundingRepositoryFake,
    stored: Funding,
    actor: Actor,
) -> None:
    with pytest.raises(InvalidFundingFunderError):
        update_many.execute(
            actor, UpdateFundingsCommand(organization_id=4, funding_ids=(8,), funder="a" * 201)
        )

    assert funding_repository.updated_many == []


@pytest.mark.parametrize(
    ("changes", "error_type"),
    [
        ({"funder": "a" * 201}, InvalidFundingFunderError),
        ({"program": "a" * 201}, InvalidFundingProgramError),
        ({"start_date": date(2026, 2, 1), "end_date": date(2026, 1, 1)}, InvalidFundingDatesError),
    ],
    ids=["funder-too-long", "program-too-long", "end-before-start"],
)
def test_update_many_rejects_an_invalid_value_even_when_no_funding_is_found(
    update_many: UpdateFundingsUseCase,
    funding_repository: FundingRepositoryFake,
    actor: Actor,
    changes: dict[str, object],
    error_type: type[Exception],
) -> None:
    command = UpdateFundingsCommand(organization_id=4, funding_ids=(99,))

    with pytest.raises(error_type):
        update_many.execute(actor, replace(command, **changes))  # type: ignore[arg-type]

    assert funding_repository.updated_many == []


def test_update_many_with_nothing_to_update_does_not_touch_the_database(
    update_many: UpdateFundingsUseCase, funding_repository: FundingRepositoryFake, actor: Actor
) -> None:
    result = update_many.execute(
        actor, UpdateFundingsCommand(organization_id=4, funding_ids=(3,), program="New")
    )

    assert result.updated_funding_ids == ()
    assert funding_repository.updated_many == []


@pytest.mark.parametrize("permissions", [without(PermissionEnum.UPDATE_FUNDINGS)])
def test_update_many_without_permission_is_denied(
    update_many: UpdateFundingsUseCase,
    funding_repository: FundingRepositoryFake,
    stored: Funding,
    actor: Actor,
) -> None:
    with pytest.raises(AccessDeniedError):
        update_many.execute(actor, UpdateFundingsCommand(organization_id=4, funding_ids=(8,), program="New"))

    assert funding_repository.updated_many == []


# --- DeleteFundings


@pytest.fixture
def delete_many(funding_repository: FundingRepositoryFake, authorizer: Authorizer) -> DeleteFundingsUseCase:
    return DeleteFundingsUseCase(funding_repository, authorizer)


def test_deletes_selected_fundings_in_one_call(
    delete_many: DeleteFundingsUseCase,
    funding_repository: FundingRepositoryFake,
    make_funding: MakeFunding,
    actor: Actor,
) -> None:
    funding_repository.add(make_funding(id=3), make_funding(id=8))

    result = delete_many.execute(actor, DeleteFundingsCommand(organization_id=4, funding_ids=(8, 3)))

    assert result == DeleteFundingsResult(deleted_funding_ids=(8, 3), skipped=())
    assert funding_repository.deleted_many == [(8, 3)]


def test_deletes_a_single_funding_as_a_list_of_one(
    delete_many: DeleteFundingsUseCase,
    funding_repository: FundingRepositoryFake,
    stored: Funding,
    actor: Actor,
) -> None:
    result = delete_many.execute(actor, DeleteFundingsCommand(organization_id=4, funding_ids=(8,)))

    assert result.deleted_funding_ids == (8,)
    assert funding_repository.deleted_many == [(8,)]


def test_delete_skips_missing_foreign_and_attached_fundings(
    delete_many: DeleteFundingsUseCase,
    funding_repository: FundingRepositoryFake,
    make_funding: MakeFunding,
    actor: Actor,
) -> None:
    funding_repository.add(
        make_funding(id=3),
        make_funding(id=5),
        make_funding(id=6, organization_id=9),
        make_funding(id=7, organization_id=None),
    )
    funding_repository.attached_ids = frozenset({5})

    result = delete_many.execute(
        actor, DeleteFundingsCommand(organization_id=4, funding_ids=(3, 5, 6, 7, 99, 3))
    )

    assert result == DeleteFundingsResult(
        deleted_funding_ids=(3,),
        skipped=(
            SkippedFunding(5, FundingSkipReason.FUNDING_IN_USE),
            SkippedFunding(6, FundingSkipReason.FUNDING_NOT_FOUND),
            SkippedFunding(7, FundingSkipReason.FUNDING_NOT_FOUND),
            SkippedFunding(99, FundingSkipReason.FUNDING_NOT_FOUND),
        ),
    )
    assert funding_repository.deleted_many == [(3,)]


def test_delete_with_nothing_deletable_does_not_touch_the_database(
    delete_many: DeleteFundingsUseCase,
    funding_repository: FundingRepositoryFake,
    stored: Funding,
    actor: Actor,
) -> None:
    funding_repository.attached_ids = frozenset({8})

    result = delete_many.execute(actor, DeleteFundingsCommand(organization_id=4, funding_ids=(8,)))

    assert result.deleted_funding_ids == ()
    assert funding_repository.deleted_many == []


@pytest.mark.parametrize("permissions", [without(PermissionEnum.DELETE_FUNDINGS)])
def test_delete_without_permission_is_denied(
    delete_many: DeleteFundingsUseCase,
    funding_repository: FundingRepositoryFake,
    stored: Funding,
    actor: Actor,
) -> None:
    with pytest.raises(AccessDeniedError):
        delete_many.execute(actor, DeleteFundingsCommand(organization_id=4, funding_ids=(8,)))

    assert funding_repository.deleted_many == []
