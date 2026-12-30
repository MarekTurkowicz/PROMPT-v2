from collections.abc import Callable

import pytest

from app.access.core.application.authorizer import Authorizer
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.access.core.domain.exceptions import AccessDeniedError
from app.organization.core.domain.exceptions import OrganizationNotFoundError
from app.project.core.domain.enums.status_category import StatusCategory
from app.project.core.domain.exceptions import InvalidColorError
from app.shared.core.domain.value_objects.position import Position
from app.shared.core.ports.api.actor import Actor
from app.task.core.application.create_task_status_use_case import CreateTaskStatusUseCase
from app.task.core.application.delete_task_statuses_use_case import DeleteTaskStatusesUseCase
from app.task.core.application.get_task_status_list_use_case import GetTaskStatusListUseCase
from app.task.core.application.reorder_task_statuses_use_case import ReorderTaskStatusesUseCase
from app.task.core.application.update_task_status_use_case import UpdateTaskStatusUseCase
from app.task.core.domain.entities.task_status import TaskStatus
from app.task.core.domain.enums.task_status_skip_reason import TaskStatusSkipReason
from app.task.core.domain.exceptions import (
    DefaultTaskStatusRequiredError,
    InvalidDefaultTaskStatusError,
    InvalidTaskStatusOrderError,
    TaskStatusNameTakenError,
    TaskStatusNotFoundError,
)
from app.task.core.domain.task_status_results import DeleteTaskStatusesResult, SkippedTaskStatus
from app.task.core.ports.api.commands.create_task_status_command import CreateTaskStatusCommand
from app.task.core.ports.api.commands.delete_task_statuses_command import DeleteTaskStatusesCommand
from app.task.core.ports.api.commands.reorder_task_statuses_command import ReorderTaskStatusesCommand
from app.task.core.ports.api.commands.update_task_status_command import UpdateTaskStatusCommand
from app.task.core.ports.api.queries.get_task_status_list_query import GetTaskStatusListQuery
from app.task.tests.conftest import ORGANIZATION_ID
from app.task.tests.fakes import OrganizationRepositoryFake, TaskStatusRepositoryFake

SUPERUSER = Actor(user_id=9, is_superuser=True)


@pytest.fixture
def get_list(
    organization_repository: OrganizationRepositoryFake,
    status_repository: TaskStatusRepositoryFake,
    authorizer: Authorizer,
) -> GetTaskStatusListUseCase:
    return GetTaskStatusListUseCase(organization_repository, status_repository, authorizer)


@pytest.fixture
def create(
    organization_repository: OrganizationRepositoryFake,
    status_repository: TaskStatusRepositoryFake,
    authorizer: Authorizer,
) -> CreateTaskStatusUseCase:
    return CreateTaskStatusUseCase(organization_repository, status_repository, authorizer)


@pytest.fixture
def update(status_repository: TaskStatusRepositoryFake, authorizer: Authorizer) -> UpdateTaskStatusUseCase:
    return UpdateTaskStatusUseCase(status_repository, authorizer)


@pytest.fixture
def reorder(
    status_repository: TaskStatusRepositoryFake, authorizer: Authorizer
) -> ReorderTaskStatusesUseCase:
    return ReorderTaskStatusesUseCase(status_repository, authorizer)


@pytest.fixture
def delete(status_repository: TaskStatusRepositoryFake, authorizer: Authorizer) -> DeleteTaskStatusesUseCase:
    return DeleteTaskStatusesUseCase(status_repository, authorizer)


def test_lists_statuses_with_their_task_counts(
    get_list: GetTaskStatusListUseCase, status_repository: TaskStatusRepositoryFake, actor: Actor
) -> None:
    status_repository.task_counts = {2: 12}

    items = get_list.execute(actor, GetTaskStatusListQuery(ORGANIZATION_ID))

    assert [(item.status.id, item.task_count) for item in items] == [(1, 0), (2, 12), (3, 0), (4, 0)]


def test_new_status_goes_to_the_end(create: CreateTaskStatusUseCase, actor: Actor) -> None:
    created = create.execute(actor, CreateTaskStatusCommand(ORGANIZATION_ID, "Test", StatusCategory.TODO))

    assert (created.position.value, created.is_default, created.is_active) == (4, False, True)


def test_first_todo_status_becomes_the_default(
    create: CreateTaskStatusUseCase, status_repository: TaskStatusRepositoryFake, actor: Actor
) -> None:
    status_repository.statuses = {}

    done = create.execute(actor, CreateTaskStatusCommand(ORGANIZATION_ID, "Done", StatusCategory.DONE))
    first = create.execute(actor, CreateTaskStatusCommand(ORGANIZATION_ID, "Todo", StatusCategory.TODO))
    second = create.execute(actor, CreateTaskStatusCommand(ORGANIZATION_ID, "Later", StatusCategory.TODO))

    assert (done.is_default, first.is_default, second.is_default) == (False, True, False)


def test_rejects_a_new_default_outside_todo(
    create: CreateTaskStatusUseCase, status_repository: TaskStatusRepositoryFake, actor: Actor
) -> None:
    before = dict(status_repository.statuses)

    with pytest.raises(InvalidDefaultTaskStatusError):
        create.execute(
            actor, CreateTaskStatusCommand(ORGANIZATION_ID, "Done", StatusCategory.DONE, is_default=True)
        )

    assert status_repository.statuses == before


def test_new_default_replaces_the_previous_one(
    create: CreateTaskStatusUseCase, status_repository: TaskStatusRepositoryFake, actor: Actor
) -> None:
    created = create.execute(
        actor, CreateTaskStatusCommand(ORGANIZATION_ID, "Test", StatusCategory.TODO, is_default=True)
    )

    assert [status.id for status in status_repository.statuses.values() if status.is_default] == [created.id]


@pytest.mark.parametrize("name", ["Review", " Review ", "Old"])
def test_name_is_unique_also_among_archived_statuses(
    create: CreateTaskStatusUseCase, actor: Actor, name: str
) -> None:
    with pytest.raises(TaskStatusNameTakenError):
        create.execute(actor, CreateTaskStatusCommand(ORGANIZATION_ID, name, StatusCategory.TODO))


def test_rejects_invalid_color(create: CreateTaskStatusUseCase, actor: Actor) -> None:
    with pytest.raises(InvalidColorError):
        create.execute(
            actor, CreateTaskStatusCommand(ORGANIZATION_ID, "Test", StatusCategory.TODO, color="red")
        )


def test_missing_organization_is_not_found(
    create: CreateTaskStatusUseCase, get_list: GetTaskStatusListUseCase
) -> None:
    with pytest.raises(OrganizationNotFoundError):
        create.execute(SUPERUSER, CreateTaskStatusCommand(99, "Test", StatusCategory.TODO))
    with pytest.raises(OrganizationNotFoundError):
        get_list.execute(SUPERUSER, GetTaskStatusListQuery(99))


def test_updates_only_the_given_fields(
    update: UpdateTaskStatusUseCase, status_repository: TaskStatusRepositoryFake, actor: Actor
) -> None:
    updated = update.execute(actor, UpdateTaskStatusCommand(ORGANIZATION_ID, 1, color="#000000"))

    assert (updated.name, updated.color.value, updated.is_default) == ("Todo", "#000000", True)
    assert status_repository.updated_fields == [("color",)]


def test_restores_an_archived_status(update: UpdateTaskStatusUseCase, actor: Actor) -> None:
    assert update.execute(actor, UpdateTaskStatusCommand(ORGANIZATION_ID, 4, is_active=True)).is_active


@pytest.mark.parametrize(
    ("command", "error"),
    [
        (UpdateTaskStatusCommand(ORGANIZATION_ID, 1, is_default=False), DefaultTaskStatusRequiredError),
        (UpdateTaskStatusCommand(ORGANIZATION_ID, 1, is_active=False), DefaultTaskStatusRequiredError),
        (UpdateTaskStatusCommand(ORGANIZATION_ID, 4, is_default=True), InvalidDefaultTaskStatusError),
        (UpdateTaskStatusCommand(ORGANIZATION_ID, 2, is_default=True), InvalidDefaultTaskStatusError),
        (UpdateTaskStatusCommand(ORGANIZATION_ID, 3, is_default=True), InvalidDefaultTaskStatusError),
        (UpdateTaskStatusCommand(ORGANIZATION_ID, 2, name="Todo"), TaskStatusNameTakenError),
        (UpdateTaskStatusCommand(ORGANIZATION_ID, 99, name="New"), TaskStatusNotFoundError),
        (UpdateTaskStatusCommand(ORGANIZATION_ID + 1, 1, name="New"), TaskStatusNotFoundError),
    ],
)
def test_rejects_invalid_update(
    update: UpdateTaskStatusUseCase, command: UpdateTaskStatusCommand, error: type[Exception]
) -> None:
    with pytest.raises(error):
        update.execute(SUPERUSER, command)


def test_reorders_active_statuses_and_keeps_archived_ones_last(
    reorder: ReorderTaskStatusesUseCase, status_repository: TaskStatusRepositoryFake, actor: Actor
) -> None:
    reorder.execute(actor, ReorderTaskStatusesCommand(ORGANIZATION_ID, (3, 1, 2)))

    ordered = status_repository.get_all_for_organization(ORGANIZATION_ID)
    assert [status.id for status in ordered] == [3, 1, 2, 4]


@pytest.mark.parametrize("status_ids", [(), (1, 2), (1, 2, 3, 4), (1, 2, 2, 3), (1, 2, 99)])
def test_order_must_contain_every_active_status_once(
    reorder: ReorderTaskStatusesUseCase, actor: Actor, status_ids: tuple[int, ...]
) -> None:
    with pytest.raises(InvalidTaskStatusOrderError):
        reorder.execute(actor, ReorderTaskStatusesCommand(ORGANIZATION_ID, status_ids))


def test_open_tasks_lose_the_deleted_status_and_finished_ones_keep_it(
    delete: DeleteTaskStatusesUseCase, status_repository: TaskStatusRepositoryFake, actor: Actor
) -> None:
    status_repository.task_counts = {2: 12, 3: 200}

    result = delete.execute(actor, DeleteTaskStatusesCommand(ORGANIZATION_ID, (2, 3)))

    assert result == DeleteTaskStatusesResult(
        deleted_status_ids=(2,), archived_status_ids=(3,), tasks_without_status=12, skipped=()
    )
    assert 2 not in status_repository.statuses
    assert not status_repository.statuses[3].is_active
    assert status_repository.task_counts == {3: 200}


def test_deletes_an_unused_closed_status(
    delete: DeleteTaskStatusesUseCase, status_repository: TaskStatusRepositoryFake, actor: Actor
) -> None:
    result = delete.execute(actor, DeleteTaskStatusesCommand(ORGANIZATION_ID, (3, 3)))

    assert (result.deleted_status_ids, result.archived_status_ids) == ((3,), ())
    assert 3 not in status_repository.statuses


def test_skips_the_default_and_unknown_statuses(delete: DeleteTaskStatusesUseCase, actor: Actor) -> None:
    result = delete.execute(actor, DeleteTaskStatusesCommand(ORGANIZATION_ID, (1, 99, 3)))

    assert result.deleted_status_ids == (3,)
    assert result.skipped == (
        SkippedTaskStatus(1, TaskStatusSkipReason.NO_OTHER_DEFAULT),
        SkippedTaskStatus(99, TaskStatusSkipReason.STATUS_NOT_FOUND),
    )


def test_suggests_the_first_todo_status_as_the_next_default(
    delete: DeleteTaskStatusesUseCase,
    status_repository: TaskStatusRepositoryFake,
    make_status: Callable[..., TaskStatus],
    actor: Actor,
) -> None:
    status_repository.statuses[5] = make_status(id=5, name="Later", position=Position(9))

    result = delete.execute(actor, DeleteTaskStatusesCommand(ORGANIZATION_ID, (1,)))

    assert result.skipped == (SkippedTaskStatus(1, TaskStatusSkipReason.DEFAULT_STATUS),)
    assert result.suggested_default_status_id == 5
    assert status_repository.statuses[1].is_default


def test_deletes_the_default_status_when_the_new_one_is_given(
    delete: DeleteTaskStatusesUseCase,
    status_repository: TaskStatusRepositoryFake,
    make_status: Callable[..., TaskStatus],
    actor: Actor,
) -> None:
    status_repository.statuses[5] = make_status(id=5, name="Later", position=Position(9))

    result = delete.execute(actor, DeleteTaskStatusesCommand(ORGANIZATION_ID, (1,), new_default_status_id=5))

    assert (result.deleted_status_ids, result.skipped) == ((1,), ())
    assert result.suggested_default_status_id is None
    assert [status.id for status in status_repository.statuses.values() if status.is_default] == [5]


@pytest.mark.parametrize(
    "new_default_id",
    [1, 2, 3, 4, 99],
    ids=["being-deleted", "in-progress", "closed", "archived", "unknown"],
)
def test_rejects_an_unsuitable_new_default(
    delete: DeleteTaskStatusesUseCase,
    status_repository: TaskStatusRepositoryFake,
    make_status: Callable[..., TaskStatus],
    actor: Actor,
    new_default_id: int,
) -> None:
    status_repository.statuses[5] = make_status(id=5, name="Later", position=Position(9))
    before = dict(status_repository.statuses)

    with pytest.raises(InvalidDefaultTaskStatusError):
        delete.execute(actor, DeleteTaskStatusesCommand(ORGANIZATION_ID, (1,), new_default_id))

    assert status_repository.statuses == before


def test_default_status_stays_when_no_other_can_replace_it(
    delete: DeleteTaskStatusesUseCase, status_repository: TaskStatusRepositoryFake, actor: Actor
) -> None:
    result = delete.execute(actor, DeleteTaskStatusesCommand(ORGANIZATION_ID, (1, 3)))

    assert result.deleted_status_ids == (3,)
    assert result.skipped == (SkippedTaskStatus(1, TaskStatusSkipReason.NO_OTHER_DEFAULT),)
    assert result.suggested_default_status_id is None
    assert status_repository.statuses[1].is_default


class TestWithoutPermissions:
    @pytest.fixture
    def permissions(self) -> frozenset[PermissionEnum]:
        return frozenset({PermissionEnum.GET_TASK_LIST})

    def test_every_use_case_is_refused(
        self,
        get_list: GetTaskStatusListUseCase,
        create: CreateTaskStatusUseCase,
        update: UpdateTaskStatusUseCase,
        reorder: ReorderTaskStatusesUseCase,
        delete: DeleteTaskStatusesUseCase,
        actor: Actor,
    ) -> None:
        with pytest.raises(AccessDeniedError):
            get_list.execute(actor, GetTaskStatusListQuery(ORGANIZATION_ID))
        with pytest.raises(AccessDeniedError):
            create.execute(actor, CreateTaskStatusCommand(ORGANIZATION_ID, "Test", StatusCategory.TODO))
        with pytest.raises(AccessDeniedError):
            update.execute(actor, UpdateTaskStatusCommand(ORGANIZATION_ID, 1, name="New"))
        with pytest.raises(AccessDeniedError):
            reorder.execute(actor, ReorderTaskStatusesCommand(ORGANIZATION_ID, (1, 2, 3)))
        with pytest.raises(AccessDeniedError):
            delete.execute(actor, DeleteTaskStatusesCommand(ORGANIZATION_ID, (2,)))
