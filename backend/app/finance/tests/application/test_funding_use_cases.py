from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from app.access.core.application.authorizer import Authorizer
from app.access.core.domain.entities.organization_access import OrganizationAccess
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
from app.organization.core.domain.entities.organization import Organization
from app.organization.core.domain.exceptions import OrganizationNotFoundError
from app.organization.core.domain.value_objects.organization_settings import (
    OrganizationSettings,
)
from app.shared.core.domain.entity_list_page import EntityListPage
from app.shared.core.ports.api.actor import Actor


class OrganizationRepositoryFake:
    def __init__(self, organization: Organization | None) -> None:
        self.organization = organization

    def get_all_ids(self) -> list[int]:
        raise AssertionError

    def exists_by_tax_id(self, tax_id: str) -> bool:
        raise AssertionError

    def get_by_id(self, organization_id: int) -> Organization | None:
        organization = self.organization
        if organization is None or organization.id != organization_id:
            return None
        return organization

    def create_obj(self, organization_entity: Organization) -> Organization:
        raise AssertionError

    def update_obj(self, organization_entity: Organization) -> Organization:
        raise AssertionError


class FundingRepositoryFake:
    def __init__(
        self,
        page: EntityListPage[Funding],
        funding: Funding | None = None,
        others: tuple[Funding, ...] = (),
        attached_ids: frozenset[int] = frozenset(),
    ) -> None:
        self.page = page
        self.funding = funding
        self.others = others
        self.attached_ids = attached_ids
        self.calls: list[tuple[int, int, int]] = []
        self.created: Funding | None = None
        self.updated: Funding | None = None
        self.deleted: list[tuple[int, ...]] = []
        self.updated_many: list[tuple[Funding, ...]] = []
        self.updated_fields: list[tuple[str, ...]] = []

    def get_funding_page_for_organization(
        self, organization_id: int, limit: int, offset: int
    ) -> EntityListPage[Funding]:
        self.calls.append((organization_id, limit, offset))
        return self.page

    def get_by_id(self, funding_id: int) -> Funding | None:
        funding = self.funding
        if funding is None or funding.id != funding_id:
            return None
        return funding

    def create_obj(self, funding_entity: Funding) -> Funding:
        self.created = funding_entity
        return replace(funding_entity, id=8)

    def update_obj(self, funding_entity: Funding, fields: tuple[str, ...]) -> Funding:
        self.updated = funding_entity
        self.updated_fields.append(fields)
        return funding_entity

    def update_many(self, funding_entities: tuple[Funding, ...], fields: tuple[str, ...]) -> None:
        self.updated_many.append(funding_entities)
        self.updated_fields.append(fields)

    def get_by_ids(self, funding_ids: tuple[int, ...]) -> tuple[Funding, ...]:
        known = (self.funding, *self.others) if self.funding is not None else self.others
        return tuple(funding for funding in known if funding.id in funding_ids)

    def get_attached_funding_ids(self, funding_ids: tuple[int, ...]) -> frozenset[int]:
        return self.attached_ids & frozenset(funding_ids)

    def delete_many(self, funding_ids: tuple[int, ...]) -> None:
        self.deleted.append(funding_ids)


class AccessRepositoryFake:
    def __init__(self, access: OrganizationAccess) -> None:
        self.access = access

    def get_organization_access(self, user_id: int, organization_id: int) -> OrganizationAccess:
        return self.access


def _organization() -> Organization:
    return Organization(
        id=4,
        name="Acme",
        tax_id=None,
        is_active=True,
        settings=OrganizationSettings(None, None, None),
    )


def _page() -> EntityListPage[Funding]:
    return EntityListPage[Funding](
        items=(
            Funding(
                id=8,
                organization_id=4,
                type=FundingType.GRANT,
                name="Culture grant",
                amount_total=Decimal("30000.00"),
            ),
        ),
        total=3,
    )


def _access(*permissions: PermissionEnum) -> OrganizationAccess:
    return OrganizationAccess(is_active_member=True, permissions=frozenset(permissions))


def _list_use_case(
    organization: Organization | None,
    access: OrganizationAccess,
) -> tuple[GetOrganizationFundingListUseCase, FundingRepositoryFake]:
    fundings = FundingRepositoryFake(_page())
    use_case = GetOrganizationFundingListUseCase(
        organization_repository=OrganizationRepositoryFake(organization),
        funding_repository=fundings,
        authorizer=Authorizer(AccessRepositoryFake(access)),
    )
    return use_case, fundings


def _create_use_case(
    organization: Organization | None,
    access: OrganizationAccess,
) -> tuple[CreateFundingUseCase, FundingRepositoryFake]:
    fundings = FundingRepositoryFake(_page())
    use_case = CreateFundingUseCase(
        organization_repository=OrganizationRepositoryFake(organization),
        funding_repository=fundings,
        authorizer=Authorizer(AccessRepositoryFake(access)),
    )
    return use_case, fundings


def test_returns_requested_page() -> None:
    use_case, fundings = _list_use_case(_organization(), _access(PermissionEnum.GET_FUNDING_LIST))

    result = use_case.execute(
        Actor(user_id=1, is_superuser=False),
        GetOrganizationFundingListQuery(organization_id=4, limit=2, offset=1),
    )

    assert result == _page()
    assert fundings.calls == [(4, 2, 1)]


def test_superuser_gets_page_without_permission() -> None:
    use_case, fundings = _list_use_case(_organization(), _access())

    use_case.execute(
        Actor(user_id=1, is_superuser=True),
        GetOrganizationFundingListQuery(organization_id=4),
    )

    assert len(fundings.calls) == 1


def test_missing_organization_is_not_found_and_skips_fundings() -> None:
    use_case, fundings = _list_use_case(None, _access(PermissionEnum.GET_FUNDING_LIST))

    with pytest.raises(OrganizationNotFoundError):
        use_case.execute(
            Actor(user_id=1, is_superuser=False),
            GetOrganizationFundingListQuery(organization_id=4),
        )
    assert fundings.calls == []


def test_missing_permission_denies_access_and_skips_fundings() -> None:
    use_case, fundings = _list_use_case(_organization(), _access())

    with pytest.raises(AccessDeniedError):
        use_case.execute(
            Actor(user_id=1, is_superuser=False),
            GetOrganizationFundingListQuery(organization_id=4),
        )
    assert fundings.calls == []


def test_creates_funding_in_the_organization() -> None:
    use_case, fundings = _create_use_case(_organization(), _access(PermissionEnum.CREATE_FUNDING))

    created = use_case.execute(
        Actor(user_id=1, is_superuser=False),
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

    assert created.id == 8
    assert fundings.created == Funding(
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


def test_create_uses_model_defaults() -> None:
    use_case, fundings = _create_use_case(_organization(), _access(PermissionEnum.CREATE_FUNDING))

    use_case.execute(
        Actor(user_id=1, is_superuser=False),
        CreateFundingCommand(organization_id=4, name="Own funds", amount_total=Decimal("100")),
    )

    assert fundings.created is not None
    assert fundings.created.type is FundingType.INTERNAL
    assert fundings.created.currency == "PLN"


@pytest.mark.parametrize(
    ("requested", "organization_currency", "expected"),
    [(None, "EUR", "EUR"), ("USD", "EUR", "USD"), (None, None, "PLN")],
)
def test_create_takes_missing_currency_from_the_organization(
    requested: str | None, organization_currency: str | None, expected: str
) -> None:
    organization = replace(_organization(), settings=OrganizationSettings(None, organization_currency, None))
    use_case, fundings = _create_use_case(organization, _access(PermissionEnum.CREATE_FUNDING))

    use_case.execute(
        Actor(user_id=1, is_superuser=False),
        CreateFundingCommand(
            organization_id=4, name="Grant", amount_total=Decimal("100"), currency=requested
        ),
    )

    assert fundings.created is not None
    assert fundings.created.currency == expected


def test_create_in_missing_organization_is_not_found() -> None:
    use_case, fundings = _create_use_case(None, _access(PermissionEnum.CREATE_FUNDING))

    with pytest.raises(OrganizationNotFoundError):
        use_case.execute(
            Actor(user_id=1, is_superuser=False),
            CreateFundingCommand(organization_id=4, name="Grant", amount_total=Decimal("1")),
        )
    assert fundings.created is None


def test_create_without_permission_is_denied() -> None:
    use_case, fundings = _create_use_case(_organization(), _access(PermissionEnum.GET_FUNDING_LIST))

    with pytest.raises(AccessDeniedError):
        use_case.execute(
            Actor(user_id=1, is_superuser=False),
            CreateFundingCommand(organization_id=4, name="Grant", amount_total=Decimal("1")),
        )
    assert fundings.created is None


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
)
def test_create_rejects_invalid_funding_without_saving(
    command: CreateFundingCommand,
    error_type: type[Exception],
) -> None:
    use_case, fundings = _create_use_case(_organization(), _access(PermissionEnum.CREATE_FUNDING))

    with pytest.raises(error_type):
        use_case.execute(Actor(user_id=1, is_superuser=False), command)
    assert fundings.created is None


def _funding(organization_id: int | None = 4) -> Funding:
    return Funding(
        id=8,
        organization_id=organization_id,
        type=FundingType.GRANT,
        name="Culture grant",
        amount_total=Decimal("30000.00"),
    )


def _get_use_case(funding: Funding | None, access: OrganizationAccess) -> GetFundingUseCase:
    return GetFundingUseCase(
        funding_repository=FundingRepositoryFake(_page(), funding),
        authorizer=Authorizer(AccessRepositoryFake(access)),
    )


def test_gets_funding_of_the_organization() -> None:
    use_case = _get_use_case(_funding(), _access(PermissionEnum.GET_FUNDING))

    funding = use_case.execute(
        Actor(user_id=1, is_superuser=False),
        GetFundingQuery(organization_id=4, funding_id=8),
    )

    assert funding == _funding()


@pytest.mark.parametrize(
    ("funding", "funding_id"),
    [
        (None, 8),
        (_funding(), 9),
        (_funding(organization_id=5), 8),
        (_funding(organization_id=None), 8),
    ],
)
def test_get_hides_missing_or_foreign_funding(funding: Funding | None, funding_id: int) -> None:
    use_case = _get_use_case(funding, _access(PermissionEnum.GET_FUNDING))

    with pytest.raises(FundingNotFoundError) as error:
        use_case.execute(
            Actor(user_id=1, is_superuser=False),
            GetFundingQuery(organization_id=4, funding_id=funding_id),
        )
    assert error.value.code == "finance.funding_not_found"


def test_get_without_permission_is_denied() -> None:
    use_case = _get_use_case(_funding(), _access(PermissionEnum.GET_FUNDING_LIST))

    with pytest.raises(AccessDeniedError):
        use_case.execute(
            Actor(user_id=1, is_superuser=False),
            GetFundingQuery(organization_id=4, funding_id=8),
        )


def _update_use_case(
    funding: Funding | None,
    access: OrganizationAccess,
) -> tuple[UpdateFundingUseCase, FundingRepositoryFake]:
    fundings = FundingRepositoryFake(_page(), funding)
    use_case = UpdateFundingUseCase(
        funding_repository=fundings,
        authorizer=Authorizer(AccessRepositoryFake(access)),
    )
    return use_case, fundings


def test_updates_only_sent_fields() -> None:
    current = replace(
        _funding(),
        funder="Ministry",
        start_date=date(2026, 1, 1),
        end_date=date(2026, 12, 31),
    )
    use_case, fundings = _update_use_case(current, _access(PermissionEnum.UPDATE_FUNDING))

    updated = use_case.execute(
        Actor(user_id=1, is_superuser=False),
        UpdateFundingCommand(
            organization_id=4,
            funding_id=8,
            name="  New name  ",
            amount_total=Decimal("45000.00"),
            end_date=None,
        ),
    )

    assert updated == replace(current, name="New name", amount_total=Decimal("45000.00"), end_date=None)
    assert fundings.updated == updated
    assert fundings.updated_fields == [("name", "amount_total", "end_date")]


def test_update_can_change_type_and_clear_dates() -> None:
    current = replace(_funding(), reporting_deadline=date(2027, 1, 31))
    use_case, fundings = _update_use_case(current, _access(PermissionEnum.UPDATE_FUNDING))

    use_case.execute(
        Actor(user_id=1, is_superuser=False),
        UpdateFundingCommand(
            organization_id=4,
            funding_id=8,
            type=FundingType.SPONSORSHIP,
            reporting_deadline=None,
        ),
    )

    assert fundings.updated is not None
    assert fundings.updated.type is FundingType.SPONSORSHIP
    assert fundings.updated.reporting_deadline is None


def test_update_checks_new_values_against_current_ones() -> None:
    current = replace(_funding(), start_date=date(2026, 6, 1))
    use_case, fundings = _update_use_case(current, _access(PermissionEnum.UPDATE_FUNDING))

    with pytest.raises(InvalidFundingDatesError):
        use_case.execute(
            Actor(user_id=1, is_superuser=False),
            UpdateFundingCommand(organization_id=4, funding_id=8, end_date=date(2026, 1, 1)),
        )
    assert fundings.updated is None


@pytest.mark.parametrize("funding", [None, _funding(organization_id=5), _funding(organization_id=None)])
def test_update_hides_missing_or_foreign_funding(funding: Funding | None) -> None:
    use_case, fundings = _update_use_case(funding, _access(PermissionEnum.UPDATE_FUNDING))

    with pytest.raises(FundingNotFoundError):
        use_case.execute(
            Actor(user_id=1, is_superuser=False),
            UpdateFundingCommand(organization_id=4, funding_id=8, name="New"),
        )
    assert fundings.updated is None


def test_update_without_permission_is_denied() -> None:
    use_case, fundings = _update_use_case(_funding(), _access(PermissionEnum.GET_FUNDING))

    with pytest.raises(AccessDeniedError):
        use_case.execute(
            Actor(user_id=1, is_superuser=False),
            UpdateFundingCommand(organization_id=4, funding_id=8, name="New"),
        )
    assert fundings.updated is None


def _delete_use_case(
    fundings: tuple[Funding, ...],
    access: OrganizationAccess,
    attached_ids: frozenset[int] = frozenset(),
) -> tuple[DeleteFundingsUseCase, FundingRepositoryFake]:
    repository = FundingRepositoryFake(_page(), others=fundings, attached_ids=attached_ids)
    use_case = DeleteFundingsUseCase(
        funding_repository=repository,
        authorizer=Authorizer(AccessRepositoryFake(access)),
    )
    return use_case, repository


def _funding_with(funding_id: int, organization_id: int | None = 4) -> Funding:
    return replace(_funding(organization_id), id=funding_id)


def test_deletes_selected_fundings_in_one_call() -> None:
    use_case, repository = _delete_use_case(
        (_funding_with(3), _funding_with(8)),
        _access(PermissionEnum.DELETE_FUNDINGS),
    )

    result = use_case.execute(
        Actor(user_id=1, is_superuser=False),
        DeleteFundingsCommand(organization_id=4, funding_ids=(8, 3)),
    )

    assert result == DeleteFundingsResult(deleted_funding_ids=(8, 3), skipped=())
    assert repository.deleted == [(8, 3)]


def test_deletes_a_single_funding_as_a_list_of_one() -> None:
    use_case, repository = _delete_use_case((_funding_with(8),), _access(PermissionEnum.DELETE_FUNDINGS))

    result = use_case.execute(
        Actor(user_id=1, is_superuser=False),
        DeleteFundingsCommand(organization_id=4, funding_ids=(8,)),
    )

    assert result.deleted_funding_ids == (8,)
    assert repository.deleted == [(8,)]


def test_delete_skips_missing_foreign_and_attached_fundings() -> None:
    use_case, repository = _delete_use_case(
        (
            _funding_with(3),
            _funding_with(5),
            _funding_with(6, organization_id=9),
            _funding_with(7, organization_id=None),
        ),
        _access(PermissionEnum.DELETE_FUNDINGS),
        attached_ids=frozenset({5}),
    )

    result = use_case.execute(
        Actor(user_id=1, is_superuser=False),
        DeleteFundingsCommand(organization_id=4, funding_ids=(3, 5, 6, 7, 99, 3)),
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
    assert repository.deleted == [(3,)]


def test_delete_with_nothing_deletable_does_not_touch_the_database() -> None:
    use_case, repository = _delete_use_case(
        (_funding_with(5),),
        _access(PermissionEnum.DELETE_FUNDINGS),
        attached_ids=frozenset({5}),
    )

    result = use_case.execute(
        Actor(user_id=1, is_superuser=False),
        DeleteFundingsCommand(organization_id=4, funding_ids=(5,)),
    )

    assert result.deleted_funding_ids == ()
    assert repository.deleted == []


def test_delete_without_permission_is_denied() -> None:
    use_case, repository = _delete_use_case((_funding_with(8),), _access(PermissionEnum.UPDATE_FUNDING))

    with pytest.raises(AccessDeniedError):
        use_case.execute(
            Actor(user_id=1, is_superuser=False),
            DeleteFundingsCommand(organization_id=4, funding_ids=(8,)),
        )
    assert repository.deleted == []


def _update_many_use_case(
    fundings: tuple[Funding, ...],
    access: OrganizationAccess,
) -> tuple[UpdateFundingsUseCase, FundingRepositoryFake]:
    repository = FundingRepositoryFake(_page(), others=fundings)
    use_case = UpdateFundingsUseCase(
        funding_repository=repository,
        authorizer=Authorizer(AccessRepositoryFake(access)),
    )
    return use_case, repository


def test_applies_the_same_change_to_selected_fundings() -> None:
    first = replace(_funding_with(3), funder="Old")
    second = replace(_funding_with(8), program="Keep")
    use_case, repository = _update_many_use_case((first, second), _access(PermissionEnum.UPDATE_FUNDINGS))

    result = use_case.execute(
        Actor(user_id=1, is_superuser=False),
        UpdateFundingsCommand(
            organization_id=4,
            funding_ids=(8, 3),
            type=FundingType.DONATION,
            funder="Ministry",
            reporting_deadline=date(2027, 1, 31),
        ),
    )

    assert result == UpdateFundingsResult(updated_funding_ids=(8, 3), skipped=())
    assert repository.updated_many == [
        (
            replace(
                second, type=FundingType.DONATION, funder="Ministry", reporting_deadline=date(2027, 1, 31)
            ),
            replace(
                first, type=FundingType.DONATION, funder="Ministry", reporting_deadline=date(2027, 1, 31)
            ),
        )
    ]
    assert repository.updated_fields == [("type", "funder", "reporting_deadline")]


def test_update_many_skips_missing_foreign_and_invalid_dates() -> None:
    late_start = replace(_funding_with(5), start_date=date(2026, 9, 1))
    use_case, repository = _update_many_use_case(
        (_funding_with(3), late_start, _funding_with(6, organization_id=9), _funding_with(7, None)),
        _access(PermissionEnum.UPDATE_FUNDINGS),
    )

    result = use_case.execute(
        Actor(user_id=1, is_superuser=False),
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
    assert repository.updated_many == [(replace(_funding_with(3), end_date=date(2026, 6, 30)),)]


def test_update_many_rejects_a_value_invalid_for_every_funding() -> None:
    use_case, repository = _update_many_use_case((_funding_with(3),), _access(PermissionEnum.UPDATE_FUNDINGS))

    with pytest.raises(InvalidFundingFunderError):
        use_case.execute(
            Actor(user_id=1, is_superuser=False),
            UpdateFundingsCommand(organization_id=4, funding_ids=(3,), funder="a" * 201),
        )
    assert repository.updated_many == []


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
    changes: dict[str, object], error_type: type[Exception]
) -> None:
    use_case, repository = _update_many_use_case((), _access(PermissionEnum.UPDATE_FUNDINGS))
    command = UpdateFundingsCommand(organization_id=4, funding_ids=(99,))

    with pytest.raises(error_type):
        use_case.execute(Actor(user_id=1, is_superuser=False), replace(command, **changes))  # type: ignore[arg-type]
    assert repository.updated_many == []


def test_update_many_with_nothing_to_update_does_not_touch_the_database() -> None:
    use_case, repository = _update_many_use_case((), _access(PermissionEnum.UPDATE_FUNDINGS))

    result = use_case.execute(
        Actor(user_id=1, is_superuser=False),
        UpdateFundingsCommand(organization_id=4, funding_ids=(3,), program="New"),
    )

    assert result.updated_funding_ids == ()
    assert repository.updated_many == []


def test_update_many_without_permission_is_denied() -> None:
    use_case, repository = _update_many_use_case((_funding_with(3),), _access(PermissionEnum.UPDATE_FUNDING))

    with pytest.raises(AccessDeniedError):
        use_case.execute(
            Actor(user_id=1, is_superuser=False),
            UpdateFundingsCommand(organization_id=4, funding_ids=(3,), program="New"),
        )
    assert repository.updated_many == []
