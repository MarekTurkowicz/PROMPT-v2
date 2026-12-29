from dataclasses import replace
from datetime import date

import pytest

from app.access.adapter.outbound.relational_db.models.user import User
from app.organization.adapter.outbound.relational_db.models.organization import Organization
from app.organization.adapter.outbound.relational_db.models.organization_member import (
    OrganizationMember,
)
from app.project.adapter.outbound.relational_db.models.milestone import Milestone
from app.project.adapter.outbound.relational_db.models.project import Project
from app.project.adapter.outbound.relational_db.repositories.project_repository import (
    ProjectRepository,
)
from app.project.core.domain.entities.milestone import Milestone as MilestoneEntity
from app.project.core.domain.enums.milestone_status import MilestoneStatus
from app.project.core.domain.enums.status_category import StatusCategory
from app.task.adapter.outbound.relational_db.models.task import Task
from app.task.adapter.outbound.relational_db.models.task_status import TaskStatus


def _project(name: str = "Alpha") -> Project:
    organization = Organization.objects.create(name=name)
    user = User.objects.create_user(email=f"{name}@example.com", password="secret-pass")
    owner = OrganizationMember.objects.create(organization=organization, user=user)
    return Project.objects.create(organization=organization, owner=owner, name=name)


def _add_tasks(milestone: Milestone, *categories: StatusCategory) -> None:
    for category in categories:
        status, _ = TaskStatus.objects.get_or_create(
            organization=milestone.project.organization, name=category.value, category=category
        )
        Task.objects.create(
            project=milestone.project, milestone=milestone, status=status, title="Task", priority=1
        )


@pytest.mark.django_db
def test_exists_only_in_its_organization() -> None:
    project = _project()
    other = _project("Other")
    repository = ProjectRepository()
    assert repository.exists_in_organization(project.pk, project.organization_id)
    assert not repository.exists_in_organization(project.pk, other.organization_id)


@pytest.mark.django_db
def test_lists_milestones_in_order_with_task_counts(django_assert_num_queries) -> None:  # type: ignore[no-untyped-def]
    project = _project()
    second = Milestone.objects.create(project=project, name="Second", position=2)
    first = Milestone.objects.create(project=project, name="First", position=1)
    third = Milestone.objects.create(project=project, name="Third", position=2)
    Milestone.objects.create(project=_project("Other"), name="Foreign")
    _add_tasks(
        first,
        StatusCategory.DONE,
        StatusCategory.DONE,
        StatusCategory.TODO,
        StatusCategory.IN_PROGRESS,
        StatusCategory.CANCELLED,
    )
    _add_tasks(second, StatusCategory.CANCELLED)
    repository = ProjectRepository()

    with django_assert_num_queries(2):  # the total and the page with its counts
        page = repository.get_milestone_page(project.pk, limit=10, offset=0)

    assert page.total == 3
    assert [(item.milestone.id, item.done_tasks, item.total_tasks) for item in page.items] == [
        (first.pk, 2, 4),
        (second.pk, 0, 0),
        (third.pk, 0, 0),
    ]
    sliced = repository.get_milestone_page(project.pk, limit=1, offset=1)
    assert [item.milestone.id for item in sliced.items] == [second.pk]
    assert sliced.total == 3


@pytest.mark.django_db
def test_creates_reads_and_updates_milestone() -> None:
    project = _project()
    repository = ProjectRepository()
    created = repository.create_milestone(
        MilestoneEntity(id=None, project_id=project.pk, name="Design", due_date=date(2026, 3, 1))
    )
    assert created.id is not None
    assert repository.get_milestone(project.pk, created.id) == created
    assert repository.get_milestone(project.pk + 1, created.id) is None

    updated = repository.update_milestone(
        replace(created, name="Build", status=MilestoneStatus.DONE, due_date=None, position=4)
    )

    assert repository.get_milestone(project.pk, created.id) == updated
    assert (updated.name, updated.status, updated.due_date, updated.position) == (
        "Build",
        MilestoneStatus.DONE,
        None,
        4,
    )
    assert updated.created_at == created.created_at
    assert created.updated_at is not None
    assert updated.updated_at is not None
    assert updated.updated_at > created.updated_at


@pytest.mark.django_db
def test_deleting_milestone_keeps_its_tasks() -> None:
    milestone = Milestone.objects.create(project=_project(), name="Design")
    _add_tasks(milestone, StatusCategory.TODO)

    ProjectRepository().delete_milestone(milestone.pk)

    assert not Milestone.objects.exists()
    assert Task.objects.get().milestone_id is None
