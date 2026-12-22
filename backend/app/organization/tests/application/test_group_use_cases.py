import pytest

from app.access.core.application.authorizer import Authorizer
from app.access.core.domain.entities.organization_access import OrganizationAccess
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.access.core.domain.exceptions import AccessDeniedError, PermissionEscalationError
from app.organization.core.application.create_group_use_case import CreateGroupUseCase
from app.organization.core.application.delete_group_use_case import DeleteGroupUseCase
from app.organization.core.application.get_group_list_use_case import GetGroupListUseCase
from app.organization.core.application.update_group_use_case import UpdateGroupUseCase
from app.organization.core.domain.entities.member_group import MemberGroup
from app.organization.core.domain.entities.organization import Organization
from app.organization.core.domain.exceptions import (
    GroupHasSubgroupsError,
    GroupNameDuplicationError,
    GroupNotFoundError,
    InvalidGroupNameError,
    InvalidGroupParentError,
    OrganizationNotFoundError,
)
from app.organization.core.domain.value_objects.organization_settings import (
    OrganizationSettings,
)
from app.organization.core.ports.api.commands.create_group_command import CreateGroupCommand
from app.organization.core.ports.api.commands.delete_group_command import DeleteGroupCommand
from app.organization.core.ports.api.commands.update_group_command import UpdateGroupCommand
from app.organization.core.ports.api.queries.get_group_list_query import GetGroupListQuery
from app.organization.tests.group_fakes import MemberGroupRepositoryFake
from app.shared.core.ports.api.actor import Actor

ACTOR = Actor(user_id=1, is_superuser=False)
ALL = frozenset(
    {
        PermissionEnum.GET_GROUP_LIST,
        PermissionEnum.CREATE_GROUP,
        PermissionEnum.UPDATE_GROUP,
        PermissionEnum.DELETE_GROUP,
    }
)
ORGANIZATION = Organization(
    id=4, name="Acme", tax_id=None, is_active=True, settings=OrganizationSettings(None, None, None)
)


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


def _tree() -> MemberGroupRepositoryFake:
    # 1 Dział IT -> 2 Zespół A -> 3 Podzespół; 4 Księgowość; 5 belongs to another organization
    return MemberGroupRepositoryFake(
        [
            MemberGroup(id=1, organization_id=4, name="Dział IT"),
            MemberGroup(id=2, organization_id=4, name="Zespół A", parent_id=1),
            MemberGroup(id=3, organization_id=4, name="Podzespół", parent_id=2),
            MemberGroup(id=4, organization_id=4, name="Księgowość"),
            MemberGroup(id=5, organization_id=9, name="Obca"),
        ]
    )


def _authorizer(permissions: frozenset[PermissionEnum] = ALL) -> Authorizer:
    return Authorizer(AccessRepositoryFake(permissions))


def test_list_returns_the_organization_groups_by_name() -> None:
    use_case = GetGroupListUseCase(OrganizationRepositoryFake(ORGANIZATION), _tree(), _authorizer())
    groups = use_case.execute(ACTOR, GetGroupListQuery(organization_id=4))
    assert [group.id for group in groups] == [1, 4, 3, 2]


def test_list_of_a_missing_organization_is_not_found() -> None:
    use_case = GetGroupListUseCase(OrganizationRepositoryFake(None), _tree(), _authorizer())
    with pytest.raises(OrganizationNotFoundError):
        use_case.execute(ACTOR, GetGroupListQuery(organization_id=4))


def test_list_without_permission_denies_access() -> None:
    use_case = GetGroupListUseCase(
        OrganizationRepositoryFake(ORGANIZATION), _tree(), _authorizer(frozenset())
    )
    with pytest.raises(AccessDeniedError):
        use_case.execute(ACTOR, GetGroupListQuery(organization_id=4))


def _create(command: CreateGroupCommand) -> tuple[MemberGroup, MemberGroupRepositoryFake]:
    groups = _tree()
    use_case = CreateGroupUseCase(OrganizationRepositoryFake(ORGANIZATION), groups, _authorizer())
    return use_case.execute(ACTOR, command), groups


def test_create_adds_a_subgroup() -> None:
    created, groups = _create(CreateGroupCommand(organization_id=4, name=" Zespół B ", parent_id=1))
    assert (created.id, created.name, created.parent_id) == (6, "Zespół B", 1)
    assert groups.groups[6] == created


def test_create_under_a_group_of_another_organization_is_not_found() -> None:
    with pytest.raises(GroupNotFoundError):
        _create(CreateGroupCommand(organization_id=4, name="Zespół B", parent_id=5))


def test_create_with_a_taken_name_is_a_conflict() -> None:
    with pytest.raises(GroupNameDuplicationError):
        _create(CreateGroupCommand(organization_id=4, name="Księgowość"))


def test_create_with_a_blank_name_is_invalid() -> None:
    with pytest.raises(InvalidGroupNameError):
        _create(CreateGroupCommand(organization_id=4, name="  "))


def test_create_in_a_missing_organization_is_not_found() -> None:
    use_case = CreateGroupUseCase(OrganizationRepositoryFake(None), _tree(), _authorizer())
    with pytest.raises(OrganizationNotFoundError):
        use_case.execute(ACTOR, CreateGroupCommand(organization_id=4, name="Zespół B"))


class GroupAccessFake:
    def __init__(self, permissions: dict[int, frozenset[PermissionEnum]] | None = None) -> None:
        self.permissions = permissions or {}

    def get_group_permissions(self, organization_id: int, group_id: int) -> frozenset[PermissionEnum]:
        return self.permissions.get(group_id, frozenset())


ADMIN_PERMISSIONS = frozenset({PermissionEnum.UPDATE_ORGANIZATION_SETTINGS, PermissionEnum.DELETE_GROUP})


def _update(
    command: UpdateGroupCommand,
    actor_permissions: frozenset[PermissionEnum] = ALL,
    actor: Actor = ACTOR,
) -> tuple[MemberGroup, MemberGroupRepositoryFake]:
    groups = _tree()
    use_case = UpdateGroupUseCase(
        groups, GroupAccessFake({4: ADMIN_PERMISSIONS}), _authorizer(actor_permissions)
    )
    return use_case.execute(actor, command), groups


def test_update_renames_and_keeps_the_rest() -> None:
    updated, _ = _update(UpdateGroupCommand(organization_id=4, group_id=2, name="Zespół Alfa"))
    assert (updated.name, updated.parent_id) == ("Zespół Alfa", 1)


def test_update_keeping_its_own_name_is_not_a_conflict() -> None:
    updated, _ = _update(
        UpdateGroupCommand(organization_id=4, group_id=4, name="Księgowość", description="Finanse")
    )
    assert updated.description == "Finanse"


def test_update_with_the_name_of_another_group_is_a_conflict() -> None:
    with pytest.raises(GroupNameDuplicationError):
        _update(UpdateGroupCommand(organization_id=4, group_id=2, name="Księgowość"))


def test_update_moves_the_group_and_can_make_it_a_root() -> None:
    moved, _ = _update(UpdateGroupCommand(organization_id=4, group_id=3, parent_id=1))
    assert moved.parent_id == 1
    root, _ = _update(UpdateGroupCommand(organization_id=4, group_id=2, parent_id=None))
    assert root.parent_id is None


@pytest.mark.parametrize("parent_id", [1, 2, 3])
def test_update_rejects_a_cycle(parent_id: int) -> None:
    with pytest.raises(InvalidGroupParentError):
        _update(UpdateGroupCommand(organization_id=4, group_id=1, parent_id=parent_id))


def test_update_of_a_group_of_another_organization_is_not_found() -> None:
    with pytest.raises(GroupNotFoundError):
        _update(UpdateGroupCommand(organization_id=4, group_id=5, name="X"))


def test_delete_removes_a_group_without_subgroups() -> None:
    groups = _tree()
    DeleteGroupUseCase(groups, _authorizer()).execute(
        ACTOR, DeleteGroupCommand(organization_id=4, group_id=3)
    )
    assert groups.deleted == [3]


def test_delete_of_a_group_with_subgroups_is_a_conflict() -> None:
    groups = _tree()
    with pytest.raises(GroupHasSubgroupsError):
        DeleteGroupUseCase(groups, _authorizer()).execute(
            ACTOR, DeleteGroupCommand(organization_id=4, group_id=2)
        )
    assert groups.deleted == []


def test_delete_without_permission_denies_access() -> None:
    groups = _tree()
    use_case = DeleteGroupUseCase(groups, _authorizer(frozenset({PermissionEnum.UPDATE_GROUP})))
    with pytest.raises(AccessDeniedError):
        use_case.execute(ACTOR, DeleteGroupCommand(organization_id=4, group_id=3))
    assert groups.deleted == []


def test_moving_under_a_group_with_permissions_the_actor_lacks_is_forbidden() -> None:
    with pytest.raises(PermissionEscalationError) as error:
        _update(UpdateGroupCommand(organization_id=4, group_id=2, parent_id=4))
    assert error.value.params["missing"] == ["organization.update_organization_settings"]


def test_moving_under_a_group_whose_permissions_the_actor_holds_is_allowed() -> None:
    moved, _ = _update(
        UpdateGroupCommand(organization_id=4, group_id=2, parent_id=4), ALL | ADMIN_PERMISSIONS
    )
    assert moved.parent_id == 4


def test_a_superuser_may_move_anywhere() -> None:
    superuser = Actor(user_id=1, is_superuser=True)
    moved, _ = _update(UpdateGroupCommand(organization_id=4, group_id=2, parent_id=4), frozenset(), superuser)
    assert moved.parent_id == 4


def test_update_saves_only_the_changed_fields() -> None:
    _, groups = _update(UpdateGroupCommand(organization_id=4, group_id=2, name="Zespół Alfa", parent_id=1))
    assert groups.updated_fields == [frozenset({"name"})]


def test_update_without_changes_does_not_save() -> None:
    _, groups = _update(UpdateGroupCommand(organization_id=4, group_id=2, name="Zespół A"))
    assert groups.updated_fields == []
