import pytest

from app.access.core.application.authorizer import Authorizer
from app.access.core.domain.entities.organization_access import OrganizationAccess
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.access.core.domain.exceptions import AccessDeniedError
from app.organization.core.application.get_organization_member_use_case import (
    GetOrganizationMemberUseCase,
)
from app.organization.core.application.get_own_member_profile_use_case import GetOwnMemberProfileUseCase
from app.organization.core.application.update_member_profile_use_case import (
    UpdateMemberProfileUseCase,
)
from app.organization.core.application.update_own_member_profile_use_case import (
    UpdateOwnMemberProfileUseCase,
)
from app.organization.core.domain.entities.organization_member import OrganizationMember
from app.organization.core.domain.enums.member_status import MemberStatus
from app.organization.core.domain.exceptions import InvalidMemberProfileError, MemberNotFoundError
from app.organization.core.domain.member_list import MemberListItem
from app.organization.core.ports.api.commands.member_profile_changes import MemberProfileChanges
from app.organization.core.ports.api.commands.update_member_profile_command import (
    UpdateMemberProfileCommand,
)
from app.organization.core.ports.api.commands.update_own_member_profile_command import (
    UpdateOwnMemberProfileCommand,
)
from app.organization.core.ports.api.queries.get_organization_member_query import (
    GetOrganizationMemberQuery,
)
from app.organization.core.ports.api.queries.get_own_member_profile_query import GetOwnMemberProfileQuery
from app.organization.tests.fakes import AccessRepositoryFake, OrganizationMemberRepositoryFake
from app.shared.core.ports.api.actor import Actor

ADMIN = Actor(user_id=1, is_superuser=False)
JAN = Actor(user_id=9, is_superuser=False)


def _item(member_id: int, user_id: int, organization_id: int = 4) -> MemberListItem:
    return MemberListItem(
        member=OrganizationMember(
            id=member_id,
            user_id=user_id,
            organization_id=organization_id,
            status=MemberStatus.ACTIVE,
            email="jan@acme.pl",
            phone="123",
            job_title="Analityk",
        ),
        first_name="Jan",
        last_name="Nowak",
        account_email="jan@example.com",
    )


def _members() -> OrganizationMemberRepositoryFake:
    return OrganizationMemberRepositoryFake(list_items=[_item(2, 9), _item(3, 10, organization_id=8)])


def _authorizer(*permissions: PermissionEnum) -> Authorizer:
    access = OrganizationAccess(is_active_member=True, permissions=frozenset(permissions))
    return Authorizer(AccessRepositoryFake(access))


def test_get_returns_the_member_of_the_organization() -> None:
    use_case = GetOrganizationMemberUseCase(
        _members(), _authorizer(PermissionEnum.GET_ORGANIZATION_MEMBER_LIST)
    )
    assert use_case.execute(ADMIN, GetOrganizationMemberQuery(4, 2)) == _item(2, 9)


def test_get_a_member_of_another_organization_is_not_found() -> None:
    use_case = GetOrganizationMemberUseCase(
        _members(), _authorizer(PermissionEnum.GET_ORGANIZATION_MEMBER_LIST)
    )
    with pytest.raises(MemberNotFoundError):
        use_case.execute(ADMIN, GetOrganizationMemberQuery(4, 3))


def test_admin_updates_only_the_sent_fields_and_clears_with_none() -> None:
    members = _members()
    use_case = UpdateMemberProfileUseCase(members, _authorizer(PermissionEnum.UPDATE_MEMBER_PROFILE))
    changes = MemberProfileChanges(phone="555", job_title=None)
    item = use_case.execute(ADMIN, UpdateMemberProfileCommand(4, 2, changes))
    assert (item.member.email, item.member.phone, item.member.job_title) == ("jan@acme.pl", "555", None)
    assert [m.phone for m in members.updated_profiles] == ["555"]
    assert members.updated_profile_fields == [{"phone", "job_title"}]


def test_updating_a_member_of_another_organization_is_not_found() -> None:
    members = _members()
    use_case = UpdateMemberProfileUseCase(members, _authorizer(PermissionEnum.UPDATE_MEMBER_PROFILE))
    with pytest.raises(MemberNotFoundError):
        use_case.execute(ADMIN, UpdateMemberProfileCommand(4, 3, MemberProfileChanges(phone="555")))
    assert members.updated_profiles == []


def test_updating_another_member_without_permission_is_denied() -> None:
    members = _members()
    use_case = UpdateMemberProfileUseCase(members, _authorizer(PermissionEnum.UPDATE_OWN_MEMBER_PROFILE))
    with pytest.raises(AccessDeniedError):
        use_case.execute(JAN, UpdateMemberProfileCommand(4, 2, MemberProfileChanges(phone="555")))
    assert members.updated_profiles == []


def test_a_too_long_value_is_invalid() -> None:
    use_case = UpdateMemberProfileUseCase(_members(), _authorizer(PermissionEnum.UPDATE_MEMBER_PROFILE))
    with pytest.raises(InvalidMemberProfileError):
        use_case.execute(ADMIN, UpdateMemberProfileCommand(4, 2, MemberProfileChanges(phone="1" * 33)))


def test_a_member_without_any_role_updates_their_own_profile() -> None:
    members = _members()
    use_case = UpdateOwnMemberProfileUseCase(members, _authorizer())
    item = use_case.execute(
        JAN, UpdateOwnMemberProfileCommand(4, MemberProfileChanges(avatar_url="https://a.pl/j.png"))
    )
    assert item.member.id == 2
    assert item.member.avatar_url == "https://a.pl/j.png"
    assert members.updated_profile_fields == [{"avatar_url"}]


def test_own_profile_of_someone_outside_the_organization_is_not_found() -> None:
    use_case = UpdateOwnMemberProfileUseCase(
        _members(), _authorizer(PermissionEnum.UPDATE_OWN_MEMBER_PROFILE)
    )
    with pytest.raises(MemberNotFoundError):
        use_case.execute(ADMIN, UpdateOwnMemberProfileCommand(4, MemberProfileChanges(phone="555")))


def test_a_member_without_any_role_reads_their_own_profile() -> None:
    use_case = GetOwnMemberProfileUseCase(_members(), _authorizer())
    assert use_case.execute(JAN, GetOwnMemberProfileQuery(4)) == _item(2, 9)


def test_reading_own_profile_outside_the_organization_is_not_found() -> None:
    use_case = GetOwnMemberProfileUseCase(_members(), _authorizer())
    with pytest.raises(MemberNotFoundError) as error:
        use_case.execute(ADMIN, GetOwnMemberProfileQuery(4))
    assert error.value.message == "You are not a member of this organization."
