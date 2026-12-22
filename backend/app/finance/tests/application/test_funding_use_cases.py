from decimal import Decimal

import pytest

from app.access.core.application.authorizer import Authorizer
from app.access.core.domain.entities.organization_access import OrganizationAccess
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.access.core.domain.exceptions import AccessDeniedError
from app.finance.core.application.get_organization_funding_list_use_case import (
    GetOrganizationFundingListUseCase,
)
from app.finance.core.domain.entities.funding import Funding
from app.finance.core.domain.enums.funding_type import FundingType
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
    def __init__(self, page: EntityListPage[Funding]) -> None:
        self.page = page
        self.calls: list[tuple[int, int, int]] = []

    def get_funding_page_for_organization(
        self, organization_id: int, limit: int, offset: int
    ) -> EntityListPage[Funding]:
        self.calls.append((organization_id, limit, offset))
        return self.page

    def create_obj(self, funding_entity: Funding) -> Funding:
        raise AssertionError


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
