from collections.abc import Callable

import pytest
from rest_framework import status
from rest_framework.test import APIClient

from app.models import Organization, OrganizationMember, Project, Task, TaskStatus
from app.task.core.domain.constants import TASK_DESCRIPTION_MAX_LENGTH

pytestmark = pytest.mark.django_db


@pytest.fixture
def new_task_url(project: Project) -> str:
    return f"/api/task/organizations/{project.organization_id}/projects/{project.pk}/tasks/"


@pytest.fixture
def tasks_url(organization: Organization) -> str:
    return f"/api/task/organizations/{organization.pk}/tasks/"


def test_creates_reads_and_updates_a_task_with_a_subtask(
    client: APIClient,
    new_task_url: str,
    tasks_url: str,
    member: OrganizationMember,
    create_status: Callable[..., TaskStatus],
) -> None:
    todo = create_status("Todo", is_default=True)
    review = create_status("Review", "in_progress")

    created = client.post(
        new_task_url, {"title": "Report", "due_date": "2026-05-01", "est_hours": "2.50"}, format="json"
    )
    assert created.status_code == status.HTTP_201_CREATED
    task = created.json()
    assert (task["status_id"], task["status_category"], task["priority"]) == (todo.pk, "todo", 3)
    assert (task["due_date"], task["est_hours"], task["created_by_id"]) == ("2026-05-01", "2.50", member.pk)

    subtask = client.post(new_task_url, {"title": "Part", "parent_id": task["id"]}, format="json").json()
    details = client.get(f"{tasks_url}{task['id']}/")
    assert details.status_code == status.HTTP_200_OK
    assert [item["id"] for item in details.json()["subtasks"]] == [subtask["id"]]
    assert (details.json()["subtask_count"], details.json()["open_subtask_count"]) == (1, 1)

    updated = client.patch(
        f"{tasks_url}{task['id']}/", {"status_id": review.pk, "due_date": None}, format="json"
    )
    assert updated.status_code == status.HTTP_200_OK
    assert (updated.json()["status_category"], updated.json()["due_date"]) == ("in_progress", None)
    assert updated.json()["title"] == "Report"


def test_chooses_a_status_after_the_old_one_was_deleted(
    client: APIClient,
    tasks_url: str,
    statuses_url: str,
    create_status: Callable[..., TaskStatus],
    create_task: Callable[..., Task],
) -> None:
    todo, review = create_status("Todo", is_default=True), create_status("Review", "in_progress")
    task = create_task("Report", review)
    client.delete(f"{statuses_url}?status_ids={review.pk}")

    waiting = client.get(f"{tasks_url}{task.pk}/").json()
    assert (waiting["status_id"], waiting["status_category"]) == (None, "in_progress")
    assert waiting["previous_status_name"] == "Review"

    chosen = client.patch(f"{tasks_url}{task.pk}/", {"status_id": todo.pk}, format="json").json()
    assert (chosen["status_id"], chosen["status_category"]) == (todo.pk, "todo")
    assert chosen["previous_status_name"] == ""


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"title": None},
        {"title": "A", "due_date": "tomorrow"},
        {"title": "A", "est_hours": "1.234"},
        {"title": "A", "status_id": None},
        {"title": "A", "parent_id": 999999},
        {"title": "A", "status_id": 999999},
        {"title": "A", "priority": 0},
        {"title": "A", "est_hours": "0"},
        {"title": "A", "start_date": "2026-05-02", "due_date": "2026-05-01"},
        {"title": "A", "description": "a" * (TASK_DESCRIPTION_MAX_LENGTH + 1)},
    ],
)
def test_rejects_invalid_new_task(client: APIClient, new_task_url: str, payload: dict[str, object]) -> None:
    response = client.post(new_task_url, payload, format="json")
    assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"title": ""},
        {"status_id": None},
        {"priority": 9},
        {"status_id": 999999},
        {"parent_id": 999999},
        {"est_hours": "0"},
        {"start_date": "2026-05-02", "due_date": "2026-05-01"},
        {"description": "a" * (TASK_DESCRIPTION_MAX_LENGTH + 1)},
    ],
)
def test_rejects_invalid_change(
    client: APIClient, tasks_url: str, create_task: Callable[..., Task], payload: dict[str, object]
) -> None:
    task = create_task("Report", None)
    response = client.patch(f"{tasks_url}{task.pk}/", payload, format="json")
    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_closed_project_is_read_only(client: APIClient, new_task_url: str, project: Project) -> None:
    Project.objects.filter(pk=project.pk).update(status="closed")

    response = client.post(new_task_url, {"title": "Report"}, format="json")

    assert (response.status_code, response.data["code"]) == (
        status.HTTP_409_CONFLICT,
        "project.project_read_only",
    )


def test_missing_task_is_not_found(client: APIClient, tasks_url: str) -> None:
    assert client.get(f"{tasks_url}999999/").status_code == status.HTTP_404_NOT_FOUND
