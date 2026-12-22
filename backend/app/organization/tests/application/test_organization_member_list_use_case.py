import pytest

from app.access.core.application.authorizer import Authorizer
from app.access.core.domain.entities.organization_access import OrganizationAccess
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.access.core.domain.exceptions import AccessDeniedError
from app.organization.core.application.get_organization_member_list_use_case import (
    GetOrganizationMemberListUseCase,
)
from app.organization.core.domain.entities.organization import Organization
from app.organization.core.domain.entities.organization_member import OrganizationMember
from app.organization.core.domain.enums.member_status import MemberStatus
from app.organization.core.domain.exceptions import OrganizationNotFoundError
from app.organization.core.domain.member_list import MemberListItem
from app.organization.core.domain.value_objects.organization_settings import (
    OrganizationSettings,
)
from app.organization.core.ports.api.queries.get_organization_member_list_query import (
    GetOrganizationMemberListQuery,
)
from app.organization.tests.fakes import OrganizationMemberRepositoryFake
from app.shared.core.ports.api.actor import Actor

ACTOR = Actor(user_id=1, is_superuser=False)


class OrganizationRepositoryFake:
    def __init__(self, organization: Organization | None) -> None:
        self.organization = organization

    def get_all_ids(self) -> list[int]:
        raise AssertionError

    def exists_by_tax_id(self, tax_id: str) -> bool:
        raise AssertionError

    def get_by_id(self, organization_id: int) -> Organization | None:
        organization = self.organization
        return organization if organization is not None and organization.id == organization_id else None

    def create_obj(self, organization_entity: Organization) -> Organization:
        raise AssertionError

    def update_obj(self, organization_entity: Organization) -> Organization:
        raise AssertionError


class AccessRepositoryFake:
    def __init__(self, permissions: frozenset[PermissionEnum]) -> None:
        self.permissions = permissions

    def get_organization_access(self, user_id: int, organization_id: int) -> OrganizationAccess:
        return OrganizationAccess(is_active_member=True, permissions=self.permissions)


ORGANIZATION = Organization(
    id=4, name="Acme", tax_id=None, is_active=True, settings=OrganizationSettings(None, None, None)
)


def _item(member_id: int, status: MemberStatus) -> MemberListItem:
    return MemberListItem(
        member=OrganizationMember(id=member_id, user_id=member_id, organization_id=4, status=status),
        first_name="Jan",
        last_name=f"Nowak {member_id}",
        account_email=f"jan{member_id}@example.com",
    )


def _use_case(
    organization: Organization | None,
    permissions: frozenset[PermissionEnum] = frozenset({PermissionEnum.GET_ORGANIZATION_MEMBER_LIST}),
) -> tuple[GetOrganizationMemberListUseCase, OrganizationMemberRepositoryFake]:
    members = OrganizationMemberRepositoryFake(
        list_items=[_item(1, MemberStatus.ACTIVE), _item(2, MemberStatus.INVITED)]
    )
    use_case = GetOrganizationMemberListUseCase(
        organization_repository=OrganizationRepositoryFake(organization),
        member_repository=members,
        authorizer=Authorizer(AccessRepositoryFake(permissions)),
    )
    return use_case, members


def test_returns_the_page_with_the_filters() -> None:
    use_case, members = _use_case(ORGANIZATION)
    page = use_case.execute(
        ACTOR,
        GetOrganizationMemberListQuery(organization_id=4, search="jan", status=MemberStatus.ACTIVE, limit=10),
    )
    assert [item.member.id for item in page.items] == [1]
    assert page.total == 1
    assert members.page_calls == [(4, "jan", MemberStatus.ACTIVE, 10, 0)]


def test_missing_organization_is_not_found_and_skips_members() -> None:
    use_case, members = _use_case(None)
    with pytest.raises(OrganizationNotFoundError):
        use_case.execute(ACTOR, GetOrganizationMemberListQuery(organization_id=4))
    assert members.page_calls == []


def test_without_permission_denies_access_and_skips_members() -> None:
    use_case, members = _use_case(ORGANIZATION, permissions=frozenset())
    with pytest.raises(AccessDeniedError):
        use_case.execute(ACTOR, GetOrganizationMemberListQuery(organization_id=4))
    assert members.page_calls == []
