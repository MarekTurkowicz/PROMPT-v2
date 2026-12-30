import pytest

from app.access.adapter.outbound.relational_db.models.role import Role
from app.access.adapter.outbound.relational_db.models.role_assignment import RoleAssignment
from app.access.adapter.outbound.relational_db.models.user import User
from app.access.adapter.outbound.relational_db.repositories.group_access_repository import (
    GroupAccessRepository,
)
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.organization.adapter.outbound.relational_db.models.member_group import MemberGroup
from app.organization.adapter.outbound.relational_db.models.organization import Organization
from app.organization.adapter.outbound.relational_db.models.organization_member import (
    OrganizationMember,
)
from app.project.adapter.outbound.relational_db.models.project import Project


@pytest.mark.django_db
def test_group_permissions_include_its_parents_and_project_grants() -> None:
    acme = Organization.objects.create(name="Acme")
    admins = MemberGroup.objects.create(organization=acme, name="Administratorzy")
    team = MemberGroup.objects.create(organization=acme, name="Zespół", parent=admins)
    admin_role = Role.objects.create(
        organization=acme, name="admin", permissions=[PermissionEnum.DELETE_GROUP.value, "unknown.code"]
    )
    team_role = Role.objects.create(
        organization=acme, name="team", permissions=[PermissionEnum.GET_GROUP_LIST.value]
    )
    RoleAssignment.objects.create(role=admin_role, group=admins)
    RoleAssignment.objects.create(role=team_role, group=team)
    project_role = Role.objects.create(
        organization=acme, name="project", permissions=[PermissionEnum.CREATE_PROJECT.value]
    )
    user = User.objects.create_user(email="owner@example.com", password="secret-pass")
    owner = OrganizationMember.objects.create(organization=acme, user=user)
    project = Project.objects.create(organization=acme, owner=owner, name="Alpha")
    RoleAssignment.objects.create(role=project_role, group=team, project=project)

    repository = GroupAccessRepository()

    assert repository.get_group_permissions(acme.pk, team.pk) == {
        PermissionEnum.DELETE_GROUP,
        PermissionEnum.GET_GROUP_LIST,
        PermissionEnum.CREATE_PROJECT,
    }
    assert repository.get_group_permissions(acme.pk, admins.pk) == {PermissionEnum.DELETE_GROUP}
    other = Organization.objects.create(name="Other")
    assert repository.get_group_permissions(other.pk, team.pk) == frozenset()
