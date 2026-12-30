from collections.abc import Callable
from datetime import date
from decimal import Decimal

import pytest

from app.access.core.application.authorizer import Authorizer
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.access.core.domain.exceptions import AccessDeniedError, InactiveMembershipError
from app.organization.tests.fakes import OrganizationMemberRepositoryFake
from app.project.core.domain.enums.project_status import ProjectStatus
from app.project.core.domain.enums.status_category import StatusCategory
from app.project.core.domain.exceptions import ProjectNotFoundError, ProjectReadOnlyError
from app.shared.core.ports.api.actor import Actor
from app.task.core.application.create_task_use_case import CreateTaskUseCase
from app.task.core.application.get_task_details_use_case import GetTaskDetailsUseCase
from app.task.core.application.update_task_use_case import UpdateTaskUseCase
from app.task.core.domain.entities.task_status import TaskStatus
from app.task.core.domain.exceptions import (
    InvalidEstimatedHoursError,
    InvalidParentTaskError,
    InvalidPriorityError,
    InvalidTaskDatesError,
    InvalidTaskStatusError,
    InvalidTaskTitleError,
    TaskNotFoundError,
)
from app.task.core.ports.api.commands.create_task_command import CreateTaskCommand
from app.task.core.ports.api.commands.update_task_command import UpdateTaskCommand
from app.task.core.ports.api.queries.get_task_details_query import GetTaskDetailsQuery
from app.task.tests.conftest import MEMBER_ID, ORGANIZATION_ID, PROJECT_ID
from app.task.tests.fakes import (
    ProjectRepositoryFake,
    TaskRepositoryFake,
    TaskStatusRepositoryFake,
)

SUPERUSER = Actor(user_id=1, is_superuser=True)
READ_ONLY = [ProjectStatus.CLOSED, ProjectStatus.CANCELLED, ProjectStatus.ARCHIVED]


@pytest.fixture
def create(
    task_repository: TaskRepositoryFake,
    status_repository: TaskStatusRepositoryFake,
    project_repository: ProjectRepositoryFake,
    member_repository: OrganizationMemberRepositoryFake,
    authorizer: Authorizer,
) -> CreateTaskUseCase:
    return CreateTaskUseCase(
        task_repository, status_repository, project_repository, member_repository, authorizer
    )


@pytest.fixture
def get_details(
    task_repository: TaskRepositoryFake, project_repository: ProjectRepositoryFake, authorizer: Authorizer
) -> GetTaskDetailsUseCase:
    return GetTaskDetailsUseCase(task_repository, project_repository, authorizer)


@pytest.fixture
def update(
    task_repository: TaskRepositoryFake,
    status_repository: TaskStatusRepositoryFake,
    project_repository: ProjectRepositoryFake,
    authorizer: Authorizer,
) -> UpdateTaskUseCase:
    return UpdateTaskUseCase(task_repository, status_repository, project_repository, authorizer)


def test_new_task_gets_the_default_status_priority_and_author(
    create: CreateTaskUseCase, actor: Actor
) -> None:
    task = create.execute(actor, CreateTaskCommand(ORGANIZATION_ID, PROJECT_ID, "Report"))

    assert (task.status_id, task.status_category) == (1, StatusCategory.TODO)
    assert (task.priority.value, task.created_by_id, task.parent_id) == (3, MEMBER_ID, None)


def test_creates_a_subtask_with_all_fields(create: CreateTaskUseCase, actor: Actor) -> None:
    task = create.execute(
        actor,
        CreateTaskCommand(
            ORGANIZATION_ID,
            PROJECT_ID,
            "Report",
            description="Text",
            priority=5,
            status_id=2,
            parent_id=2,
            start_date=date(2026, 1, 1),
            due_date=date(2026, 1, 2),
            est_hours=Decimal("2.5"),
        ),
    )

    assert (task.status_id, task.status_category) == (2, StatusCategory.IN_PROGRESS)
    assert (task.parent_id, task.description, task.priority.value) == (2, "Text", 5)
    assert task.est_hours is not None
    assert task.est_hours.value == Decimal("2.5")


def test_without_any_status_the_task_starts_as_todo_without_one(
    create: CreateTaskUseCase, status_repository: TaskStatusRepositoryFake, actor: Actor
) -> None:
    status_repository.statuses = {}

    task = create.execute(actor, CreateTaskCommand(ORGANIZATION_ID, PROJECT_ID, "Report"))

    assert (task.status_id, task.status_category) == (None, StatusCategory.TODO)


@pytest.mark.parametrize(
    ("command", "error"),
    [
        (CreateTaskCommand(ORGANIZATION_ID, 99, "A"), ProjectNotFoundError),
        (CreateTaskCommand(ORGANIZATION_ID + 1, PROJECT_ID, "A"), ProjectNotFoundError),
        (CreateTaskCommand(ORGANIZATION_ID, PROJECT_ID, " "), InvalidTaskTitleError),
        (CreateTaskCommand(ORGANIZATION_ID, PROJECT_ID, "A", priority=6), InvalidPriorityError),
        (
            CreateTaskCommand(ORGANIZATION_ID, PROJECT_ID, "A", est_hours=Decimal(0)),
            InvalidEstimatedHoursError,
        ),
        (
            CreateTaskCommand(
                ORGANIZATION_ID,
                PROJECT_ID,
                "A",
                start_date=date(2026, 1, 2),
                due_date=date(2026, 1, 1),
            ),
            InvalidTaskDatesError,
        ),
        (CreateTaskCommand(ORGANIZATION_ID, PROJECT_ID, "A", status_id=99), InvalidTaskStatusError),
        (CreateTaskCommand(ORGANIZATION_ID, PROJECT_ID, "A", status_id=4), InvalidTaskStatusError),
        (CreateTaskCommand(ORGANIZATION_ID, PROJECT_ID, "A", status_id=3), InvalidTaskStatusError),
        (CreateTaskCommand(ORGANIZATION_ID, PROJECT_ID, "A", parent_id=99), InvalidParentTaskError),
        (CreateTaskCommand(ORGANIZATION_ID, PROJECT_ID, "A", parent_id=6), InvalidParentTaskError),
    ],
    ids=[
        "no-project",
        "foreign-project",
        "title",
        "priority",
        "hours",
        "dates",
        "unknown-status",
        "archived-status",
        "hidden-status",
        "unknown-parent",
        "parent-of-another-project",
    ],
)
def test_rejects_invalid_new_task(
    create: CreateTaskUseCase, command: CreateTaskCommand, error: type[Exception]
) -> None:
    with pytest.raises(error):
        create.execute(SUPERUSER, command)


def test_author_must_be_a_member(
    create: CreateTaskUseCase, member_repository: OrganizationMemberRepositoryFake
) -> None:
    member_repository.members = []

    with pytest.raises(InactiveMembershipError):
        create.execute(SUPERUSER, CreateTaskCommand(ORGANIZATION_ID, PROJECT_ID, "Report"))


@pytest.mark.parametrize("project_status", READ_ONLY)
def test_tasks_of_a_finished_project_are_read_only(
    create: CreateTaskUseCase, update: UpdateTaskUseCase, get_details: GetTaskDetailsUseCase, actor: Actor
) -> None:
    with pytest.raises(ProjectReadOnlyError):
        create.execute(actor, CreateTaskCommand(ORGANIZATION_ID, PROJECT_ID, "Report"))
    with pytest.raises(ProjectReadOnlyError):
        update.execute(actor, UpdateTaskCommand(ORGANIZATION_ID, 1, title="New"))

    assert get_details.execute(actor, GetTaskDetailsQuery(ORGANIZATION_ID, 1)).task.id == 1


def test_details_count_subtasks_of_every_level(get_details: GetTaskDetailsUseCase, actor: Actor) -> None:
    details = get_details.execute(actor, GetTaskDetailsQuery(ORGANIZATION_ID, 1))

    assert [subtask.id for subtask in details.subtasks] == [2, 4]
    assert (details.subtask_count, details.open_subtask_count) == (3, 2)


@pytest.mark.parametrize(("organization_id", "task_id"), [(ORGANIZATION_ID, 99), (ORGANIZATION_ID + 1, 1)])
def test_missing_or_foreign_task_is_not_found(
    get_details: GetTaskDetailsUseCase, update: UpdateTaskUseCase, organization_id: int, task_id: int
) -> None:
    with pytest.raises(TaskNotFoundError):
        get_details.execute(SUPERUSER, GetTaskDetailsQuery(organization_id, task_id))
    with pytest.raises(TaskNotFoundError):
        update.execute(SUPERUSER, UpdateTaskCommand(organization_id, task_id, title="New"))


def test_updates_and_saves_only_the_given_fields(
    update: UpdateTaskUseCase, task_repository: TaskRepositoryFake, actor: Actor
) -> None:
    task = update.execute(actor, UpdateTaskCommand(ORGANIZATION_ID, 1, title="New", est_hours=None))

    assert (task.title, task.est_hours, task.priority.value) == ("New", None, 3)
    assert task_repository.saved_fields == frozenset({"title", "est_hours"})


def test_choosing_a_status_sets_the_category_and_clears_the_previous_name(
    update: UpdateTaskUseCase, task_repository: TaskRepositoryFake, actor: Actor
) -> None:
    task = update.execute(actor, UpdateTaskCommand(ORGANIZATION_ID, 5, status_id=1))

    assert (task.status_id, task.status_category, task.previous_status_name) == (1, StatusCategory.TODO, "")
    assert task_repository.saved_fields == frozenset({"status_id", "status_category", "previous_status_name"})


def test_sending_the_current_unavailable_status_again_changes_nothing(
    update: UpdateTaskUseCase, task_repository: TaskRepositoryFake, actor: Actor
) -> None:
    task = update.execute(actor, UpdateTaskCommand(ORGANIZATION_ID, 3, status_id=3))

    assert (task.status_id, task_repository.saved_fields) == (3, None)


def test_task_can_be_finished_with_open_subtasks(
    update: UpdateTaskUseCase,
    status_repository: TaskStatusRepositoryFake,
    make_status: Callable[..., TaskStatus],
    actor: Actor,
) -> None:
    status_repository.statuses[9] = make_status(id=9, name="Finished", category=StatusCategory.DONE)

    task = update.execute(actor, UpdateTaskCommand(ORGANIZATION_ID, 1, status_id=9))

    assert task.status_category is StatusCategory.DONE


@pytest.mark.parametrize("parent_id", [4, None])
def test_moves_a_subtask(update: UpdateTaskUseCase, actor: Actor, parent_id: int | None) -> None:
    task = update.execute(actor, UpdateTaskCommand(ORGANIZATION_ID, 2, parent_id=parent_id))

    assert task.parent_id == parent_id


@pytest.mark.parametrize("parent_id", [1, 2, 3, 6, 99])
def test_task_cannot_be_moved_under_itself_its_subtask_or_another_project(
    update: UpdateTaskUseCase, actor: Actor, parent_id: int
) -> None:
    with pytest.raises(InvalidParentTaskError):
        update.execute(actor, UpdateTaskCommand(ORGANIZATION_ID, 1, parent_id=parent_id))


class TestWithoutPermissions:
    @pytest.fixture
    def permissions(self) -> frozenset[PermissionEnum]:
        return frozenset({PermissionEnum.GET_TASK_LIST})

    def test_every_use_case_is_refused(
        self,
        create: CreateTaskUseCase,
        get_details: GetTaskDetailsUseCase,
        update: UpdateTaskUseCase,
        actor: Actor,
    ) -> None:
        with pytest.raises(AccessDeniedError):
            create.execute(actor, CreateTaskCommand(ORGANIZATION_ID, PROJECT_ID, "Report"))
        with pytest.raises(AccessDeniedError):
            get_details.execute(actor, GetTaskDetailsQuery(ORGANIZATION_ID, 1))
        with pytest.raises(AccessDeniedError):
            update.execute(actor, UpdateTaskCommand(ORGANIZATION_ID, 1, title="New"))
