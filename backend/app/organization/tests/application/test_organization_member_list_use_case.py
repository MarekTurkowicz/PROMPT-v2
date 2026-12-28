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
from app.organization.tests.fakes import (
    AccessRepositoryFake,
    OrganizationMemberRepositoryFake,
    OrganizationRepositoryFake,
)
from app.shared.core.ports.api.actor import Actor

ACTOR = Actor(user_id=1, is_superuser=False)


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
        authorizer=Authorizer(
            AccessRepositoryFake(
                OrganizationAccess(
                    is_active_member=True, permissions=permissions, is_organization_active=True
                )
            )
        ),
    )
    return use_case, members


def test_returns_the_page_with_the_filters() -> None:
    use_case, members = _use_case(ORGANIZATION)
    page = use_case.execute(
        ACTOR,
        GetOrganizationMemberListQuery(
            organization_id=4, search="nowak 1", status=MemberStatus.ACTIVE, limit=10
        ),
    )
    assert [item.member.id for item in page.items] == [1]
    assert page.total == 1
    assert members.page_calls == [(4, "nowak 1", MemberStatus.ACTIVE, 10, 0)]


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


def test_search_that_matches_nobody_returns_an_empty_page() -> None:
    use_case, _ = _use_case(ORGANIZATION)
    page = use_case.execute(ACTOR, GetOrganizationMemberListQuery(organization_id=4, search="zzz"))
    assert page.items == ()
    assert page.total == 0
