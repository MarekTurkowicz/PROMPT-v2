from dataclasses import replace
from datetime import date, datetime

import pytest

from app.access.core.application.authorizer import Authorizer
from app.access.core.domain.entities.organization_access import OrganizationAccess
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.access.core.domain.exceptions import AccessDeniedError
from app.activity.core.domain.entities.activity_log import ActivityLog
from app.activity.core.domain.enums.activity_action import ActivityAction
from app.activity.core.domain.enums.entity_type import EntityType
from app.activity.core.ports.api.queries.get_activity_list_query import GetActivityListQuery
from app.organization.core.domain.entities.organization_member import OrganizationMember
from app.organization.core.domain.enums.member_status import MemberStatus
from app.project.core.application.create_milestone_use_case import CreateMilestoneUseCase
from app.project.core.application.delete_milestone_use_case import DeleteMilestoneUseCase
from app.project.core.application.get_milestone_list_use_case import GetMilestoneListUseCase
from app.project.core.application.update_milestone_use_case import UpdateMilestoneUseCase
from app.project.core.domain.entities.milestone import Milestone
from app.project.core.domain.entities.milestone_progress import MilestoneProgress
from app.project.core.domain.entities.project import Project
from app.project.core.domain.enums.milestone_status import MilestoneStatus
from app.project.core.domain.exceptions import (
    InvalidMilestoneNameError,
    MilestoneNotFoundError,
    ProjectNotFoundError,
)
from app.project.core.ports.api.commands.create_milestone_command import CreateMilestoneCommand
from app.project.core.ports.api.commands.delete_milestone_command import DeleteMilestoneCommand
from app.project.core.ports.api.commands.update_milestone_command import UpdateMilestoneCommand
from app.project.core.ports.api.queries.get_milestone_list_query import GetMilestoneListQuery
from app.shared.core.domain.entity_list_page import EntityListPage
from app.shared.core.ports.api.actor import Actor

ACTOR = Actor(user_id=1, is_superuser=False)
SUPERUSER = Actor(user_id=99, is_superuser=True)


def _milestone() -> Milestone:
    return Milestone(id=3, project_id=8, name="Design", due_date=date(2026, 3, 1))


class ProjectRepositoryFake:
    """Project 8 of organization 4 with milestone 3."""

    def __init__(self) -> None:
        self.milestones = {3: _milestone()}
        self.updates = 0

    def exists_in_organization(self, project_id: int, organization_id: int) -> bool:
        return (project_id, organization_id) == (8, 4)

    def get_milestone_page(
        self, project_id: int, limit: int, offset: int
    ) -> EntityListPage[MilestoneProgress]:
        items = tuple(MilestoneProgress(item, 0, 0) for item in self.milestones.values())
        return EntityListPage(items=items, total=len(items))

    def get_milestone(self, project_id: int, milestone_id: int) -> Milestone | None:
        milestone = self.milestones.get(milestone_id)
        return milestone if milestone is not None and milestone.project_id == project_id else None

    def create_milestone(self, milestone: Milestone) -> Milestone:
        saved = replace(milestone, id=5)
        self.milestones[5] = saved
        return saved

    def update_milestone(self, milestone: Milestone) -> Milestone:
        assert milestone.id is not None
        self.updates += 1
        self.milestones[milestone.id] = milestone
        return milestone

    def delete_milestone(self, milestone_id: int) -> None:
        del self.milestones[milestone_id]

    def get_project_page_for_organization(
        self, organization_id: int, limit: int, offset: int
    ) -> EntityListPage[Project]:
        raise AssertionError

    def create_obj(self, project_entity: Project) -> Project:
        raise AssertionError


class MemberRepositoryFake:
    def get_member_by_user_id(self, organization_id: int, user_id: int) -> OrganizationMember | None:
        if user_id != ACTOR.user_id:
            return None
        return OrganizationMember(
            id=2, user_id=user_id, organization_id=organization_id, status=MemberStatus.ACTIVE
        )

    def exists(self, organization_id: int, user_id: int) -> bool:
        raise AssertionError

    def get_by_id(self, member_id: int) -> OrganizationMember | None:
        raise AssertionError

    def create_obj(self, member_entity: OrganizationMember) -> OrganizationMember:
        raise AssertionError


class ActivityLogRepositoryFake:
    def __init__(self) -> None:
        self.entries: list[ActivityLog] = []

    def create_log_entry(self, entry: ActivityLog) -> ActivityLog:
        self.entries.append(entry)
        return entry

    def get_list(self, query: GetActivityListQuery) -> EntityListPage[ActivityLog]:
        raise AssertionError

    def delete_older_than(self, organization_id: int, cutoff: datetime) -> int:
        raise AssertionError


class AccessRepositoryFake:
    def __init__(self, *permissions: PermissionEnum) -> None:
        self.permissions = frozenset(permissions)

    def get_organization_access(self, user_id: int, organization_id: int) -> OrganizationAccess:
        return OrganizationAccess(is_active_member=True, permissions=self.permissions)


class Setup:
    def __init__(self, *permissions: PermissionEnum) -> None:
        self.projects = ProjectRepositoryFake()
        self.log = ActivityLogRepositoryFake()
        authorizer = Authorizer(AccessRepositoryFake(*permissions))
        members = MemberRepositoryFake()
        self.list = GetMilestoneListUseCase(self.projects, authorizer)
        self.create = CreateMilestoneUseCase(self.projects, members, self.log, authorizer)
        self.update = UpdateMilestoneUseCase(self.projects, members, self.log, authorizer)
        self.delete = DeleteMilestoneUseCase(self.projects, members, self.log, authorizer)


def _manager() -> Setup:
    return Setup(PermissionEnum.MANAGE_MILESTONES)


def test_lists_milestones_of_the_project() -> None:
    page = Setup(PermissionEnum.GET_MILESTONES).list.execute(
        ACTOR, GetMilestoneListQuery(organization_id=4, project_id=8)
    )
    assert [item.milestone for item in page.items] == [_milestone()]


def test_list_of_project_of_another_organization_is_not_found() -> None:
    with pytest.raises(ProjectNotFoundError):
        Setup(PermissionEnum.GET_MILESTONES).list.execute(
            ACTOR, GetMilestoneListQuery(organization_id=9, project_id=8)
        )


def test_creates_milestone_and_logs_it() -> None:
    setup = _manager()
    created = setup.create.execute(
        ACTOR, CreateMilestoneCommand(organization_id=4, project_id=8, name=" Build ")
    )
    assert created.name == "Build"
    [entry] = setup.log.entries
    assert (entry.organization_id, entry.actor_id, entry.entity_id) == (4, 2, 5)
    assert entry.entity_type is EntityType.MILESTONE
    assert entry.action is ActivityAction.CREATED
    assert entry.changes == {
        "name": (None, "Build"),
        "status": (None, "planned"),
        "due_date": (None, None),
        "position": (None, 0),
    }


def test_superuser_without_membership_is_logged_without_actor() -> None:
    setup = Setup()
    setup.create.execute(SUPERUSER, CreateMilestoneCommand(organization_id=4, project_id=8, name="Build"))
    assert setup.log.entries[0].actor_id is None


def test_updates_only_sent_fields_and_logs_the_differences() -> None:
    setup = _manager()
    updated = setup.update.execute(
        ACTOR,
        UpdateMilestoneCommand(
            organization_id=4,
            project_id=8,
            milestone_id=3,
            name="Design",
            status=MilestoneStatus.DONE,
            due_date=None,
        ),
    )
    assert updated == replace(_milestone(), status=MilestoneStatus.DONE, due_date=None)
    [entry] = setup.log.entries
    assert entry.action is ActivityAction.UPDATED
    assert entry.changes == {"status": ("planned", "done"), "due_date": ("2026-03-01", None)}


def test_update_without_differences_saves_and_logs_nothing() -> None:
    setup = _manager()
    setup.update.execute(
        ACTOR, UpdateMilestoneCommand(organization_id=4, project_id=8, milestone_id=3, name=" Design ")
    )
    assert setup.projects.updates == 0
    assert setup.log.entries == []


def test_update_with_invalid_name_saves_nothing() -> None:
    setup = _manager()
    with pytest.raises(InvalidMilestoneNameError):
        setup.update.execute(
            ACTOR, UpdateMilestoneCommand(organization_id=4, project_id=8, milestone_id=3, name=" ")
        )
    assert setup.projects.updates == 0
    assert setup.log.entries == []


def test_deletes_milestone_and_logs_it() -> None:
    setup = _manager()
    setup.delete.execute(ACTOR, DeleteMilestoneCommand(organization_id=4, project_id=8, milestone_id=3))
    assert setup.projects.milestones == {}
    [entry] = setup.log.entries
    assert entry.action is ActivityAction.DELETED
    assert entry.entity_id == 3
    assert entry.changes["name"] == ("Design", None)


def test_unknown_milestone_is_not_found() -> None:
    setup = _manager()
    with pytest.raises(MilestoneNotFoundError):
        setup.delete.execute(ACTOR, DeleteMilestoneCommand(organization_id=4, project_id=8, milestone_id=7))
    assert setup.log.entries == []


def test_view_permission_does_not_allow_changes() -> None:
    setup = Setup(PermissionEnum.GET_MILESTONES)
    with pytest.raises(AccessDeniedError):
        setup.create.execute(ACTOR, CreateMilestoneCommand(organization_id=4, project_id=8, name="Build"))
    with pytest.raises(AccessDeniedError):
        setup.update.execute(
            ACTOR, UpdateMilestoneCommand(organization_id=4, project_id=8, milestone_id=3, name="X")
        )
    with pytest.raises(AccessDeniedError):
        setup.delete.execute(ACTOR, DeleteMilestoneCommand(organization_id=4, project_id=8, milestone_id=3))
    assert setup.projects.milestones == {3: _milestone()}
    assert setup.log.entries == []


def test_list_requires_permission() -> None:
    with pytest.raises(AccessDeniedError):
        _manager().list.execute(ACTOR, GetMilestoneListQuery(organization_id=4, project_id=8))
