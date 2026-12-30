from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FutureTimeoutError
from contextlib import AbstractContextManager as ContextManager
from dataclasses import replace
from datetime import date

import pytest
from django.db import IntegrityError, connection, transaction

from app.models import Organization, OrganizationMember, Project, Task, TaskStatus
from app.project.core.domain.enums.status_category import StatusCategory
from app.task.adapter.outbound.relational_db.repositories.task_repository import TaskRepository
from app.task.core.domain.entities.task import Task as TaskEntity
from app.task.core.domain.exceptions import (
    InvalidParentTaskError,
    InvalidTaskDatesError,
    InvalidTaskStatusError,
    TaskNotFoundError,
)

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize(
    ("only_without_status", "titles"),
    [(False, ["waiting early", "waiting", "early", "late", "undated"]), (True, ["waiting early", "waiting"])],
)
def test_tasks_without_a_status_come_first(
    organization: Organization,
    create_status: Callable[..., TaskStatus],
    create_task: Callable[..., Task],
    only_without_status: bool,
    titles: list[str],
) -> None:
    todo = create_status("Todo")
    create_task("undated", todo)
    create_task("late", todo, due_date=date(2026, 5, 1))
    create_task("early", todo, due_date=date(2026, 1, 1))
    create_task("waiting", None)
    create_task("waiting early", None, due_date=date(2026, 9, 1))

    page = TaskRepository().get_task_page_for_organization(
        organization_id=organization.pk,
        today=date(2026, 3, 1),
        project_id=None,
        only_overdue=False,
        only_without_status=only_without_status,
        limit=10,
        offset=0,
    )

    assert [task.title for task in page.items] == titles
    assert page.total == len(titles)
    assert (page.items[0].status_id, page.items[0].status_category) == (None, StatusCategory.TODO)


@pytest.fixture
def repository() -> TaskRepository:
    return TaskRepository()


def test_creates_and_reads_a_task(
    repository: TaskRepository,
    project: Project,
    member: OrganizationMember,
    make_task: Callable[..., TaskEntity],
) -> None:
    created = repository.create_obj(
        make_task(id=None, project_id=project.pk, status_id=None, created_by_id=member.pk)
    )

    assert created.id is not None
    assert repository.get_by_id(created.id) == created
    assert (created.created_by_id, created.created_at is not None) == (member.pk, True)
    assert repository.get_by_id(created.id + 1) is None


def test_returns_descendants_of_every_level_in_one_query(
    repository: TaskRepository,
    create_task: Callable[..., Task],
    django_assert_num_queries: Callable[[int], ContextManager[object]],
) -> None:
    root, other = create_task("root", None), create_task("other", None)
    child = create_task("child", None, parent=root)
    grandchild = create_task("grandchild", None, parent=child)
    create_task("foreign", None, parent=other)

    with django_assert_num_queries(1):
        descendants = repository.get_descendants(root.pk)

    assert [task.id for task in descendants] == [child.pk, grandchild.pk]


def test_descendants_end_even_when_the_data_has_a_cycle(
    repository: TaskRepository, create_task: Callable[..., Task]
) -> None:
    first = create_task("first", None)
    second = create_task("second", None, parent=first)
    Task.objects.filter(pk=first.pk).update(parent=second)

    assert {task.id for task in repository.get_descendants(first.pk)} == {first.pk, second.pk}


def test_update_keeps_the_fields_changed_by_someone_else(
    repository: TaskRepository,
    create_status: Callable[..., TaskStatus],
    create_task: Callable[..., Task],
) -> None:
    model = create_task("Old", create_status("Review"))
    stale = repository.get_by_id(model.pk)
    assert stale is not None
    Task.objects.filter(pk=model.pk).update(status=None, previous_status_name="Review")

    updated = repository.update_obj(replace(stale, title="New"), frozenset({"title"}))

    assert (updated.title, updated.status_id, updated.previous_status_name) == ("New", None, "Review")
    assert updated.updated_at is not None
    assert updated.updated_at > model.updated_at


def test_updating_a_deleted_task_is_not_found(
    repository: TaskRepository, make_task: Callable[..., TaskEntity]
) -> None:
    with pytest.raises(TaskNotFoundError):
        repository.update_obj(make_task(id=999_999), frozenset({"title"}))


def test_dates_made_invalid_by_someone_else_are_rejected(
    repository: TaskRepository, create_task: Callable[..., Task]
) -> None:
    model = create_task("Report", None, start_date=date(2026, 1, 1))
    stale = repository.get_by_id(model.pk)
    assert stale is not None
    Task.objects.filter(pk=model.pk).update(start_date=date(2026, 6, 1))

    with pytest.raises(InvalidTaskDatesError):
        repository.update_obj(replace(stale, due_date=date(2026, 3, 1)), frozenset({"due_date"}))


@pytest.mark.django_db(transaction=True)
def test_other_integrity_errors_are_not_reported_as_invalid_dates(
    repository: TaskRepository, create_task: Callable[..., Task]
) -> None:
    task = repository.get_by_id(create_task("Report", None).pk)
    assert task is not None

    with pytest.raises(IntegrityError):
        repository.update_obj(replace(task, created_by_id=999_999), frozenset({"created_by_id"}))


@pytest.fixture(params=["deleted", "archived"])
def unavailable_status(request: pytest.FixtureRequest, create_status: Callable[..., TaskStatus]) -> int:
    status = create_status("Review", is_active=request.param == "deleted")
    status_id: int = status.pk
    if request.param == "deleted":
        status.delete()
    return status_id


def test_new_task_cannot_get_a_status_that_has_just_become_unavailable(
    repository: TaskRepository,
    project: Project,
    make_task: Callable[..., TaskEntity],
    unavailable_status: int,
) -> None:
    with pytest.raises(InvalidTaskStatusError):
        repository.create_obj(make_task(id=None, project_id=project.pk, status_id=unavailable_status))

    assert not Task.objects.exists()


def test_task_cannot_change_to_a_status_that_has_just_become_unavailable(
    repository: TaskRepository, create_task: Callable[..., Task], unavailable_status: int
) -> None:
    task = repository.get_by_id(create_task("Report", None).pk)
    assert task is not None

    with pytest.raises(InvalidTaskStatusError):
        repository.update_obj(replace(task, status_id=unavailable_status), frozenset({"status_id"}))


def test_task_cannot_be_saved_under_its_own_subtask(
    repository: TaskRepository, create_task: Callable[..., Task]
) -> None:
    root = create_task("root", None)
    child = create_task("child", None, parent=root)
    task = repository.get_by_id(root.pk)
    assert task is not None

    with pytest.raises(InvalidParentTaskError):
        repository.update_obj(replace(task, parent_id=child.pk), frozenset({"parent_id"}))

    root.refresh_from_db()
    assert root.parent_id is None


@pytest.mark.django_db(transaction=True)
def test_parallel_moves_cannot_create_a_cycle(
    repository: TaskRepository, create_task: Callable[..., Task]
) -> None:
    first, second = create_task("first", None), create_task("second", None)
    first_child = create_task("first child", None, parent=first)
    second_child = create_task("second child", None, parent=second)

    def move(task_id: int, parent_id: int) -> None:
        task = repository.get_by_id(task_id)
        assert task is not None
        repository.update_obj(replace(task, parent_id=parent_id), frozenset({"parent_id"}))

    def move_in_another_connection(task_id: int, parent_id: int) -> None:
        try:
            move(task_id, parent_id)
        finally:
            connection.close()

    with ThreadPoolExecutor(max_workers=1) as executor:
        with transaction.atomic():
            move(first.pk, second_child.pk)
            parallel = executor.submit(move_in_another_connection, second.pk, first_child.pk)
            with pytest.raises(FutureTimeoutError):
                parallel.result(timeout=1)
        with pytest.raises(InvalidParentTaskError):
            parallel.result(timeout=10)

    second.refresh_from_db()
    assert second.parent_id is None


def test_new_task_takes_the_category_of_its_status(
    repository: TaskRepository,
    project: Project,
    make_task: Callable[..., TaskEntity],
    create_status: Callable[..., TaskStatus],
) -> None:
    done = create_status("Accepted", "done")

    created = repository.create_obj(
        make_task(id=None, project_id=project.pk, status_id=done.pk, status_category=StatusCategory.TODO)
    )

    assert created.status_category is StatusCategory.DONE
    assert repository.get_by_id(created.id or 0) == created


def test_changed_status_always_changes_the_category(
    repository: TaskRepository,
    create_status: Callable[..., TaskStatus],
    create_task: Callable[..., Task],
) -> None:
    done = create_status("Accepted", "done")
    task = repository.get_by_id(create_task("Report", create_status("Todo")).pk)
    assert task is not None

    updated = repository.update_obj(replace(task, status_id=done.pk), frozenset({"status_id"}))

    assert (updated.status_id, updated.status_category) == (done.pk, StatusCategory.DONE)
