from collections.abc import Callable

import pytest
from rest_framework import status
from rest_framework.test import APIClient

from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.models import Organization, Task, TaskStatus

pytestmark = pytest.mark.django_db


def test_creates_lists_updates_and_reorders(client: APIClient, statuses_url: str) -> None:
    todo = client.post(statuses_url, {"name": "Todo", "category": "todo"}, format="json")
    done = client.post(statuses_url, {"name": "Done", "category": "done", "color": "#00ff00"}, format="json")

    assert (todo.status_code, done.status_code) == (status.HTTP_201_CREATED, status.HTTP_201_CREATED)
    assert todo.json() == {
        "id": todo.data["id"],
        "name": "Todo",
        "category": "todo",
        "color": "#94a3b8",
        "position": 0,
        "is_default": True,
        "is_active": True,
    }

    renamed = client.patch(f"{statuses_url}{done.data['id']}/", {"name": "Finished"}, format="json")
    assert (renamed.status_code, renamed.data["name"]) == (status.HTTP_200_OK, "Finished")

    order = {"status_ids": [done.data["id"], todo.data["id"]]}
    reordered = client.put(f"{statuses_url}order/", order, format="json")
    assert reordered.status_code == status.HTTP_204_NO_CONTENT
    listed = client.get(statuses_url)
    assert listed.status_code == status.HTTP_200_OK
    assert [(item["name"], item["task_count"]) for item in listed.json()["items"]] == [
        ("Finished", 0),
        ("Todo", 0),
    ]


def test_deletes_statuses_and_shows_the_tasks_left_without_one(
    client: APIClient,
    statuses_url: str,
    organization: Organization,
    create_status: Callable[..., TaskStatus],
    create_task: Callable[..., Task],
) -> None:
    todo = create_status("Todo", is_default=True)
    review, accepted = create_status("Review", "in_progress"), create_status("Accepted", "done")
    create_task("open", review)
    create_task("finished", accepted)

    response = client.delete(f"{statuses_url}?status_ids={todo.pk},{review.pk},{accepted.pk}")

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {
        "deleted_status_ids": [review.pk],
        "archived_status_ids": [accepted.pk],
        "tasks_without_status": 1,
        "skipped": [{"status_id": todo.pk, "reason": "no_other_default"}],
        "suggested_default_status_id": None,
    }
    tasks_url = f"/api/task/organizations/{organization.pk}/tasks/"
    waiting = client.get(tasks_url, {"without_status": "true"}).json()
    assert [
        (task["title"], task["status_id"], task["status_category"], task["previous_status_name"])
        for task in waiting["items"]
    ] == [("open", None, "in_progress", "Review")]
    everything = client.get(tasks_url).json()
    assert [(task["title"], task["status_category"]) for task in everything["items"]] == [
        ("open", "in_progress"),
        ("finished", "done"),
    ]


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"name": "A"},
        {"name": "A", "category": "unknown"},
        {"name": "A", "category": "todo", "color": "red"},
    ],
)
def test_rejects_invalid_status(client: APIClient, statuses_url: str, payload: dict[str, object]) -> None:
    response = client.post(statuses_url, payload, format="json")
    assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.parametrize("status_ids", ["", "a", "-1", "1.5", ",".join(["1"] * 101)])
def test_rejects_invalid_ids_to_delete(client: APIClient, statuses_url: str, status_ids: str) -> None:
    response = client.delete(f"{statuses_url}?status_ids={status_ids}")
    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_default_status_is_deleted_after_confirming_the_suggested_one(
    client: APIClient, statuses_url: str, create_status: Callable[..., TaskStatus]
) -> None:
    todo, later = create_status("Todo", is_default=True), create_status("Later")

    warning = client.delete(f"{statuses_url}?status_ids={todo.pk}").json()
    assert warning["skipped"] == [{"status_id": todo.pk, "reason": "default_status"}]
    assert warning["suggested_default_status_id"] == later.pk

    rejected = client.delete(f"{statuses_url}?status_ids={todo.pk}&new_default_status_id=999999")
    assert (rejected.status_code, rejected.data["code"]) == (
        status.HTTP_400_BAD_REQUEST,
        "task.invalid_default_status",
    )

    confirmed = client.delete(f"{statuses_url}?status_ids={todo.pk}&new_default_status_id={later.pk}")
    assert confirmed.json()["deleted_status_ids"] == [todo.pk]
    assert [(item["name"], item["is_default"]) for item in client.get(statuses_url).json()["items"]] == [
        ("Later", True)
    ]


def test_default_status_outside_todo_is_rejected(
    client: APIClient, statuses_url: str, create_status: Callable[..., TaskStatus]
) -> None:
    create_status("Todo", is_default=True)
    done = create_status("Done", "done")

    created = client.post(
        statuses_url, {"name": "Closed", "category": "done", "is_default": True}, format="json"
    )
    updated = client.patch(f"{statuses_url}{done.pk}/", {"is_default": True}, format="json")

    for response in (created, updated):
        assert (response.status_code, response.data["code"]) == (
            status.HTTP_400_BAD_REQUEST,
            "task.invalid_default_status",
        )
    assert TaskStatus.objects.get(is_default=True).name == "Todo"


def test_taken_name_and_the_only_default_are_conflicts(
    client: APIClient, statuses_url: str, create_status: Callable[..., TaskStatus]
) -> None:
    todo = create_status("Todo", is_default=True)

    taken = client.post(statuses_url, {"name": "Todo", "category": "todo"}, format="json")
    disabled = client.patch(f"{statuses_url}{todo.pk}/", {"is_active": False}, format="json")

    assert (taken.status_code, taken.data["code"]) == (
        status.HTTP_409_CONFLICT,
        "task.status_name_taken",
    )
    assert (disabled.status_code, disabled.data["code"]) == (
        status.HTTP_409_CONFLICT,
        "task.default_status_required",
    )


def test_requires_login(statuses_url: str) -> None:
    assert APIClient().get(statuses_url).status_code == status.HTTP_401_UNAUTHORIZED


class TestWithoutPermissions:
    @pytest.fixture
    def permissions(self) -> frozenset[PermissionEnum]:
        return frozenset({PermissionEnum.GET_TASK_LIST})

    def test_is_forbidden(self, client: APIClient, statuses_url: str) -> None:
        assert client.get(statuses_url).status_code == status.HTTP_403_FORBIDDEN
