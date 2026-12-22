from datetime import date

import pytest

from app.access.core.application.authorizer import Authorizer
from app.access.core.domain.entities.organization_access import OrganizationAccess
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.access.core.domain.exceptions import AccessDeniedError
from app.organization.core.domain.entities.organization import Organization
from app.organization.core.domain.entities.organization_member import OrganizationMember
from app.organization.core.domain.enums.member_status import MemberStatus
from app.organization.core.domain.exceptions import OrganizationNotFoundError
from app.organization.core.domain.value_objects.organization_settings import (
    OrganizationSettings,
)
from app.project.core.application.create_project_use_case import CreateProjectUseCase
from app.project.core.application.get_organization_project_list_use_case import (
    GetOrganizationProjectListUseCase,
)
from app.project.core.domain.entities.project import Project
from app.project.core.domain.enums.project_status import ProjectStatus
from app.project.core.domain.exceptions import (
    InvalidProjectDatesError,
    InvalidProjectOwnerError,
)
from app.project.core.ports.api.commands.create_project_command import (
    CreateProjectCommand,
)
from app.project.core.ports.api.queries.get_organization_project_list_query import (
    GetOrganizationProjectListQuery,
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


class ProjectRepositoryFake:
    def __init__(self, page: EntityListPage[Project]) -> None:
        self.page = page
        self.calls: list[tuple[int, int, int]] = []
        self.created: Project | None = None

    def exists_in_organization(self, project_id: int, organization_id: int) -> bool:
        raise AssertionError

    def get_project_page_for_organization(
        self, organization_id: int, limit: int, offset: int
    ) -> EntityListPage[Project]:
        self.calls.append((organization_id, limit, offset))
        return self.page

    def create_obj(self, project_entity: Project) -> Project:
        self.created = project_entity
        return Project(
            id=8,
            organization_id=project_entity.organization_id,
            owner_id=project_entity.owner_id,
            name=project_entity.name,
            status=project_entity.status,
            description=project_entity.description,
            start_date=project_entity.start_date,
            end_date=project_entity.end_date,
        )


class MemberRepositoryFake:
    def __init__(self, member: OrganizationMember | None) -> None:
        self.member = member

    def exists(self, organization_id: int, user_id: int) -> bool:
        raise AssertionError

    def get_by_id(self, member_id: int) -> OrganizationMember | None:
        member = self.member
        if member is None or member.id != member_id:
            return None
        return member

    def get_member_by_user_id(self, organization_id: int, user_id: int) -> OrganizationMember | None:
        raise AssertionError

    def create_obj(self, member_entity: OrganizationMember) -> OrganizationMember:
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


def _page() -> EntityListPage[Project]:
    return EntityListPage[Project](
        items=(
            Project(
                id=8,
                organization_id=4,
                owner_id=2,
                name="Alpha",
                status=ProjectStatus.PLANNED,
            ),
        ),
        total=3,
    )


def _member() -> OrganizationMember:
    return OrganizationMember(
        id=2,
        user_id=1,
        organization_id=4,
        status=MemberStatus.ACTIVE,
    )


def _list_use_case(
    organization: Organization | None,
    page: EntityListPage[Project],
    access: OrganizationAccess,
) -> tuple[GetOrganizationProjectListUseCase, ProjectRepositoryFake]:
    projects = ProjectRepositoryFake(page)
    use_case = GetOrganizationProjectListUseCase(
        organization_repository=OrganizationRepositoryFake(organization),
        project_repository=projects,
        authorizer=Authorizer(AccessRepositoryFake(access)),
    )
    return use_case, projects


def _create_use_case(
    organization: Organization | None,
    member: OrganizationMember | None,
    access: OrganizationAccess,
) -> tuple[CreateProjectUseCase, ProjectRepositoryFake]:
    projects = ProjectRepositoryFake(_page())
    use_case = CreateProjectUseCase(
        organization_repository=OrganizationRepositoryFake(organization),
        member_repository=MemberRepositoryFake(member),
        project_repository=projects,
        authorizer=Authorizer(AccessRepositoryFake(access)),
    )
    return use_case, projects


def test_returns_requested_page() -> None:
    page = _page()
    use_case, projects = _list_use_case(
        _organization(),
        page,
        OrganizationAccess(
            is_active_member=True,
            permissions=frozenset({PermissionEnum.GET_PROJECT_LIST}),
        ),
    )
    result = use_case.execute(
        Actor(user_id=1, is_superuser=False),
        GetOrganizationProjectListQuery(organization_id=4, limit=2, offset=1),
    )
    assert result == page
    assert projects.calls == [(4, 2, 1)]


def test_missing_organization_is_not_found_and_skips_projects() -> None:
    use_case, projects = _list_use_case(
        None,
        _page(),
        OrganizationAccess(
            is_active_member=True,
            permissions=frozenset({PermissionEnum.GET_PROJECT_LIST}),
        ),
    )
    with pytest.raises(OrganizationNotFoundError):
        use_case.execute(
            Actor(user_id=1, is_superuser=False),
            GetOrganizationProjectListQuery(organization_id=4),
        )
    assert projects.calls == []


def test_missing_permission_denies_access_and_skips_projects() -> None:
    use_case, projects = _list_use_case(
        _organization(),
        _page(),
        OrganizationAccess(is_active_member=True, permissions=frozenset()),
    )
    with pytest.raises(AccessDeniedError):
        use_case.execute(
            Actor(user_id=1, is_superuser=False),
            GetOrganizationProjectListQuery(organization_id=4),
        )
    assert projects.calls == []


def test_creates_project_for_member_of_the_organization() -> None:
    use_case, projects = _create_use_case(
        _organization(),
        _member(),
        OrganizationAccess(
            is_active_member=True,
            permissions=frozenset({PermissionEnum.CREATE_PROJECT}),
        ),
    )
    created = use_case.execute(
        Actor(user_id=1, is_superuser=False),
        CreateProjectCommand(
            organization_id=4,
            owner_id=2,
            name="  Alpha  ",
            description="Opis",
            status=ProjectStatus.ACTIVE,
        ),
    )
    assert created.id == 8
    assert created.name == "Alpha"
    assert projects.created is not None
    assert projects.created.organization_id == 4
    assert projects.created.owner_id == 2
    assert projects.created.status is ProjectStatus.ACTIVE
    assert projects.created.description == "Opis"


def test_rejects_owner_from_another_organization() -> None:
    use_case, projects = _create_use_case(
        _organization(),
        OrganizationMember(
            id=2,
            user_id=1,
            organization_id=9,
            status=MemberStatus.ACTIVE,
        ),
        OrganizationAccess(
            is_active_member=True,
            permissions=frozenset({PermissionEnum.CREATE_PROJECT}),
        ),
    )
    with pytest.raises(InvalidProjectOwnerError) as error:
        use_case.execute(
            Actor(user_id=1, is_superuser=False),
            CreateProjectCommand(organization_id=4, owner_id=2, name="Alpha"),
        )
    assert error.value.code == "project.invalid_owner"
    assert projects.created is None


@pytest.mark.parametrize("member_status", [MemberStatus.INVITED, MemberStatus.SUSPENDED, MemberStatus.LEFT])
def test_rejects_owner_who_is_not_an_active_member(member_status: MemberStatus) -> None:
    use_case, projects = _create_use_case(
        _organization(),
        OrganizationMember(id=2, user_id=1, organization_id=4, status=member_status),
        OrganizationAccess(
            is_active_member=True,
            permissions=frozenset({PermissionEnum.CREATE_PROJECT}),
        ),
    )
    with pytest.raises(InvalidProjectOwnerError):
        use_case.execute(
            Actor(user_id=1, is_superuser=False),
            CreateProjectCommand(organization_id=4, owner_id=2, name="Alpha"),
        )
    assert projects.created is None


def test_create_in_missing_organization_is_not_found() -> None:
    use_case, projects = _create_use_case(
        None,
        _member(),
        OrganizationAccess(
            is_active_member=True,
            permissions=frozenset({PermissionEnum.CREATE_PROJECT}),
        ),
    )
    with pytest.raises(OrganizationNotFoundError):
        use_case.execute(
            Actor(user_id=1, is_superuser=False),
            CreateProjectCommand(organization_id=4, owner_id=2, name="Alpha"),
        )
    assert projects.created is None


def test_create_without_permission_denies_access() -> None:
    use_case, projects = _create_use_case(
        _organization(),
        _member(),
        OrganizationAccess(is_active_member=True, permissions=frozenset()),
    )
    with pytest.raises(AccessDeniedError):
        use_case.execute(
            Actor(user_id=1, is_superuser=False),
            CreateProjectCommand(organization_id=4, owner_id=2, name="Alpha"),
        )
    assert projects.created is None


def test_create_rejects_end_date_before_start_date() -> None:
    use_case, projects = _create_use_case(
        _organization(),
        _member(),
        OrganizationAccess(
            is_active_member=True,
            permissions=frozenset({PermissionEnum.CREATE_PROJECT}),
        ),
    )
    with pytest.raises(InvalidProjectDatesError):
        use_case.execute(
            Actor(user_id=1, is_superuser=False),
            CreateProjectCommand(
                organization_id=4,
                owner_id=2,
                name="Alpha",
                start_date=date(2026, 2, 1),
                end_date=date(2026, 1, 1),
            ),
        )
    assert projects.created is None
