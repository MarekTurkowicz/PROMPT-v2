from collections.abc import Callable
from dataclasses import replace

import pytest

from app.models import Organization, Project, Task, TaskStatus
from app.task.adapter.outbound.relational_db.mappers.task_status_mapper import TaskStatusMapper
from app.task.adapter.outbound.relational_db.repositories.task_status_repository import (
    TaskStatusRepository,
)
from app.task.core.domain.entities.task_status import TaskStatus as TaskStatusEntity
from app.task.core.domain.exceptions import (
    DefaultTaskStatusRequiredError,
    InvalidDefaultTaskStatusError,
    TaskStatusNameTakenError,
    TaskStatusNotFoundError,
)

pytestmark = pytest.mark.django_db


@pytest.fixture
def repository() -> TaskStatusRepository:
    return TaskStatusRepository()


def test_reads_only_the_shared_statuses_of_the_organization(
    repository: TaskStatusRepository,
    organization: Organization,
    other_organization: Organization,
    project: Project,
    create_status: Callable[..., TaskStatus],
) -> None:
    second = create_status("Second", position=1, is_active=False)
    first = create_status("First", position=0)
    create_status("Project only", project=project)
    create_status("Foreign", organization=other_organization)

    statuses = repository.get_all_for_organization(organization.pk)

    assert statuses == [TaskStatusMapper.to_entity(first), TaskStatusMapper.to_entity(second)]


def test_counts_tasks_per_status(
    repository: TaskStatusRepository,
    organization: Organization,
    create_status: Callable[..., TaskStatus],
    create_task: Callable[..., Task],
) -> None:
    used = create_status("Used")
    create_status("Unused")
    create_task("a", used)
    create_task("b", used)
    create_task("c", None)

    assert repository.get_task_counts(organization.pk) == {used.pk: 2}


def test_new_default_replaces_the_previous_one_only_in_its_organization(
    repository: TaskStatusRepository,
    organization: Organization,
    other_organization: Organization,
    create_status: Callable[..., TaskStatus],
    make_status: Callable[..., TaskStatusEntity],
) -> None:
    old = create_status("Old", is_default=True)
    foreign = create_status("Foreign", organization=other_organization, is_default=True)

    created = repository.create_obj(
        make_status(id=None, organization_id=organization.pk, name="New", is_default=True)
    )
    assert set(TaskStatus.objects.filter(is_default=True).values_list("pk", flat=True)) == {
        created.id,
        foreign.pk,
    }

    old.refresh_from_db()
    repository.update_obj(replace(TaskStatusMapper.to_entity(old), is_default=True), ("is_default",))
    assert set(TaskStatus.objects.filter(is_default=True).values_list("pk", flat=True)) == {
        old.pk,
        foreign.pk,
    }


def test_taken_name_is_a_conflict_and_changes_nothing(
    repository: TaskStatusRepository,
    organization: Organization,
    create_status: Callable[..., TaskStatus],
    make_status: Callable[..., TaskStatusEntity],
) -> None:
    default = create_status("Todo", is_default=True)

    with pytest.raises(TaskStatusNameTakenError):
        repository.create_obj(
            make_status(id=None, organization_id=organization.pk, name="Todo", is_default=True)
        )

    assert TaskStatus.objects.get().pk == default.pk
    assert TaskStatus.objects.get().is_default


def test_updating_a_deleted_status_is_not_found(
    repository: TaskStatusRepository, organization: Organization, make_status: Callable[..., TaskStatusEntity]
) -> None:
    with pytest.raises(TaskStatusNotFoundError):
        repository.update_obj(make_status(id=99, organization_id=organization.pk), ("name",))


def test_editing_the_name_keeps_a_default_set_in_parallel(
    repository: TaskStatusRepository, create_status: Callable[..., TaskStatus]
) -> None:
    create_status("Todo", is_default=True)
    later = create_status("Later")
    stale = TaskStatusMapper.to_entity(later)
    repository.update_obj(replace(stale, is_default=True), ("is_default",))

    updated = repository.update_obj(replace(stale, name="Renamed"), ("name",))

    assert (updated.name, updated.is_default) == ("Renamed", True)
    assert TaskStatus.objects.get(is_default=True).pk == later.pk


def test_editing_the_old_default_does_not_take_the_place_of_the_new_one(
    repository: TaskStatusRepository, create_status: Callable[..., TaskStatus]
) -> None:
    todo = create_status("Todo", is_default=True)
    stale = TaskStatusMapper.to_entity(todo)
    later = create_status("Later")
    repository.update_obj(replace(TaskStatusMapper.to_entity(later), is_default=True), ("is_default",))

    repository.update_obj(replace(stale, name="Renamed"), ("name",))

    assert TaskStatus.objects.get(is_default=True).pk == later.pk


def test_cannot_archive_a_status_made_the_default_in_parallel(
    repository: TaskStatusRepository, create_status: Callable[..., TaskStatus]
) -> None:
    later = create_status("Later")
    stale = TaskStatusMapper.to_entity(later)
    repository.update_obj(replace(stale, is_default=True), ("is_default",))

    with pytest.raises(DefaultTaskStatusRequiredError):
        repository.update_obj(replace(stale, is_active=False), ("is_active",))

    assert TaskStatus.objects.get(is_default=True).is_active


def test_status_archived_in_parallel_does_not_become_the_default(
    repository: TaskStatusRepository, create_status: Callable[..., TaskStatus]
) -> None:
    todo = create_status("Todo", is_default=True)
    later = create_status("Later")
    stale = TaskStatusMapper.to_entity(later)
    repository.update_obj(replace(stale, is_active=False), ("is_active",))

    with pytest.raises(InvalidDefaultTaskStatusError):
        repository.update_obj(replace(stale, is_default=True), ("is_default",))

    assert TaskStatus.objects.get(is_default=True).pk == todo.pk


def test_sets_the_order(
    repository: TaskStatusRepository, organization: Organization, create_status: Callable[..., TaskStatus]
) -> None:
    ids = [create_status(name, position=index).pk for index, name in enumerate("abc")]

    repository.set_order((ids[2], ids[0], ids[1]))

    ordered = repository.get_all_for_organization(organization.pk)
    assert [status.id for status in ordered] == [ids[2], ids[0], ids[1]]


def test_deleting_a_status_leaves_its_tasks_without_one(
    repository: TaskStatusRepository,
    create_status: Callable[..., TaskStatus],
    create_task: Callable[..., Task],
) -> None:
    review, todo = create_status("Review", "in_progress"), create_status("Todo")
    cleared, untouched = create_task("a", review), create_task("b", todo)

    assert repository.delete_and_clear_tasks(review.pk) == 1

    updated_at = cleared.updated_at
    cleared.refresh_from_db()
    untouched.refresh_from_db()
    assert (cleared.status_id, untouched.status_id) == (None, todo.pk)
    assert (cleared.status_category, cleared.previous_status_name) == ("in_progress", "Review")
    assert (untouched.status_category, untouched.previous_status_name) == ("todo", "")
    assert cleared.updated_at > updated_at
    assert not TaskStatus.objects.filter(pk=review.pk).exists()
    assert repository.delete_and_clear_tasks(review.pk) == 0


def test_deletes_a_status_only_when_unused(
    repository: TaskStatusRepository,
    create_status: Callable[..., TaskStatus],
    create_task: Callable[..., Task],
) -> None:
    used, unused = create_status("Used", "done"), create_status("Unused", "done")
    task = create_task("a", used)

    assert repository.delete_if_unused(used.pk) is False
    assert repository.delete_if_unused(unused.pk) is True

    task.refresh_from_db()
    assert task.status_id == used.pk
    assert list(TaskStatus.objects.all()) == [used]
