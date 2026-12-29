import pytest
from rest_framework import status
from rest_framework.test import APIClient

from app.annotation.core.domain.constants import COMMENT_CONTENT_MAX_LENGTH, THREAD_REPLIES_MAX_COUNT
from app.models import (
    ActivityLog,
    Comment,
    Notification,
    Organization,
    OrganizationMember,
    Project,
    Role,
    RoleAssignment,
    Task,
    TaskStatus,
    User,
)

pytestmark = pytest.mark.django_db


@pytest.fixture
def author() -> OrganizationMember:
    organization = Organization.objects.create(name="Acme")
    user = User.objects.create_user(email="ann@example.com", first_name="Ann", last_name="Lee")
    member = OrganizationMember.objects.create(organization=organization, user=user, status="active")
    role = Role.objects.create(
        organization=organization,
        name="Commenter",
        permissions=[
            "annotation.get_comment_list",
            "annotation.create_comment",
            "annotation.update_comment",
            "annotation.delete_comment",
        ],
    )
    RoleAssignment.objects.create(role=role, member=member)
    return member


@pytest.fixture
def task(author: OrganizationMember) -> Task:
    organization = author.organization
    project = Project.objects.create(organization=organization, owner=author, name="Alpha")
    task_status = TaskStatus.objects.create(organization=organization, name="Todo", category="todo")
    return Task.objects.create(project=project, status=task_status, title="Task", priority=3)


@pytest.fixture
def client(author: OrganizationMember) -> APIClient:
    client = APIClient()
    client.force_authenticate(user=author.user)
    return client


def _task_url(task: Task) -> str:
    return f"/api/annotation/organizations/{task.project.organization_id}/tasks/{task.pk}/comments/"


def _project_url(task: Task) -> str:
    project = task.project
    return f"/api/annotation/organizations/{project.organization_id}/projects/{project.pk}/comments/"


def test_creates_a_thread_and_lists_it(client: APIClient, author: OrganizationMember, task: Task) -> None:
    root = client.post(_task_url(task), {"content": "Hello"}, format="json")
    reply = client.post(_task_url(task), {"content": "Hi", "parent_id": root.data["id"]}, format="json")
    page = client.get(_task_url(task), {"limit": 5})

    assert (root.status_code, reply.status_code) == (status.HTTP_201_CREATED, status.HTTP_201_CREATED)
    assert root.data["author_id"] == author.pk
    assert page.status_code == status.HTTP_200_OK
    names = {"author_first_name": "Ann", "author_last_name": "Lee"}
    assert page.json() == {
        "items": [{**root.json(), **names, "replies": [{**reply.json(), **names}]}],
        "total": 1,
        "offset": 0,
        "limit": 5,
    }


def test_project_comments_have_their_own_endpoint(client: APIClient, task: Task) -> None:
    created = client.post(_project_url(task), {"content": "Hello"}, format="json")

    assert created.status_code == status.HTTP_201_CREATED
    assert (created.data["task_id"], created.data["project_id"]) == (None, task.project_id)
    assert client.get(_project_url(task)).data["total"] == 1
    assert client.get(_task_url(task)).data["total"] == 0


@pytest.mark.parametrize("payload", [{}, {"content": "  "}, {"content": "Hi", "parent_id": 0}])
def test_rejects_invalid_data(client: APIClient, task: Task, payload: dict[str, object]) -> None:
    response = client.post(_task_url(task), payload, format="json")

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert not Comment.objects.exists()


def test_too_long_content_names_the_field(client: APIClient, author: OrganizationMember, task: Task) -> None:
    comment = Comment.objects.create(task=task, author=author, content="Old")
    payload = {"content": "x" * (COMMENT_CONTENT_MAX_LENGTH + 1)}

    created = client.post(_task_url(task), payload, format="json")
    edited = client.patch(_comment_url(comment, author.organization_id), payload, format="json")

    for response in (created, edited):
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert list(response.json()) == ["content"]
    assert [saved.content for saved in Comment.objects.all()] == ["Old"]


def test_a_stored_comment_over_the_current_limit_is_reported(
    client: APIClient, author: OrganizationMember, task: Task
) -> None:
    length = COMMENT_CONTENT_MAX_LENGTH + 1
    comment = Comment.objects.create(task=task, author=author, content="x" * length)

    response = client.get(_task_url(task))

    assert response.status_code == status.HTTP_409_CONFLICT
    body = response.json()
    assert (body["code"], body["params"]) == (
        "annotation.stored_comment_too_long",
        {"comment_id": comment.pk, "length": length, "max_length": COMMENT_CONTENT_MAX_LENGTH},
    )


def test_a_reply_over_the_thread_limit_is_a_conflict(
    client: APIClient, author: OrganizationMember, task: Task
) -> None:
    full, other = (Comment.objects.create(task=task, author=author, content=text) for text in ("a", "b"))
    Comment.objects.bulk_create(
        Comment(task=task, author=author, content="Reply", parent=full)
        for _ in range(THREAD_REPLIES_MAX_COUNT)
    )

    rejected = client.post(_task_url(task), {"content": "Hi", "parent_id": full.pk}, format="json")
    accepted = client.post(_task_url(task), {"content": "Hi", "parent_id": other.pk}, format="json")

    assert (rejected.status_code, accepted.status_code) == (
        status.HTTP_409_CONFLICT,
        status.HTTP_201_CREATED,
    )
    body = rejected.json()
    assert (body["code"], body["params"]) == (
        "annotation.thread_replies_limit_reached",
        {"comment_id": full.pk, "max_count": THREAD_REPLIES_MAX_COUNT},
    )


def test_rejects_a_reply_to_a_comment_of_another_object(client: APIClient, task: Task) -> None:
    parent = client.post(_project_url(task), {"content": "Hello"}, format="json")

    response = client.post(_task_url(task), {"content": "Hi", "parent_id": parent.data["id"]}, format="json")

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.data["code"] == "annotation.invalid_parent_comment"


def test_task_of_another_organization_is_not_found(client: APIClient, task: Task) -> None:
    other = Organization.objects.create(name="Other")
    owner = OrganizationMember.objects.create(organization=other, user=User.objects.create_user("b@x.pl"))
    project = Project.objects.create(organization=other, owner=owner, name="Beta")
    Task.objects.filter(pk=task.pk).update(project=project)
    url = _task_url(task)

    assert client.get(url).status_code == status.HTTP_404_NOT_FOUND
    assert client.post(url, {"content": "Hello"}, format="json").status_code == status.HTTP_404_NOT_FOUND


def _comment_url(comment: Comment, organization_id: int) -> str:
    return f"/api/annotation/organizations/{organization_id}/comments/{comment.pk}/"


def test_author_edits_and_deletes_the_comment(
    client: APIClient, author: OrganizationMember, task: Task
) -> None:
    comment = Comment.objects.create(task=task, author=author, content="Old")
    Comment.objects.create(task=task, author=author, content="Reply", parent=comment)
    url = _comment_url(comment, author.organization_id)

    edited = client.patch(url, {"content": "New"}, format="json")
    assert (edited.status_code, edited.data["content"]) == (status.HTTP_200_OK, "New")
    assert client.patch(url, {"content": " "}, format="json").status_code == status.HTTP_400_BAD_REQUEST

    assert client.delete(url).status_code == status.HTTP_204_NO_CONTENT
    assert not Comment.objects.exists()
    assert client.delete(url).status_code == status.HTTP_404_NOT_FOUND


def test_only_a_moderator_deletes_a_comment_of_another_member(
    client: APIClient, author: OrganizationMember, task: Task
) -> None:
    other = OrganizationMember.objects.create(
        organization=author.organization, user=User.objects.create_user("bob@example.com")
    )
    comment = Comment.objects.create(task=task, author=other, content="Bob")
    url = _comment_url(comment, author.organization_id)

    assert client.patch(url, {"content": "New"}, format="json").status_code == status.HTTP_403_FORBIDDEN
    assert client.delete(url).status_code == status.HTTP_403_FORBIDDEN

    role = Role.objects.create(
        organization=author.organization, name="Moderator", permissions=["annotation.moderate_comments"]
    )
    RoleAssignment.objects.create(role=role, member=author)
    assert client.delete(url).status_code == status.HTTP_204_NO_CONTENT


def _active_member(organization: Organization, account_email: str) -> OrganizationMember:
    user = User.objects.create_user(account_email)
    return OrganizationMember.objects.create(organization=organization, user=user, status="active")


def test_a_mention_notifies_the_member_once(
    client: APIClient, author: OrganizationMember, task: Task
) -> None:
    bob = _active_member(author.organization, "bob@example.com")
    outsider = _active_member(Organization.objects.create(name="Other"), "eve@example.com")
    content = f"@[member:{bob.pk}] @[member:{bob.pk}] @[member:{author.pk}] @[member:{outsider.pk}]"

    created = client.post(_task_url(task), {"content": content}, format="json")

    assert created.status_code == status.HTTP_201_CREATED
    entry = ActivityLog.objects.get()
    assert (entry.entity_type, entry.entity_id, entry.action, entry.actor_id) == (
        "comment",
        created.data["id"],
        "created",
        author.pk,
    )
    notification = Notification.objects.get()
    assert (notification.recipient_id, notification.activity_log_entry_id) == (bob.pk, entry.pk)
    assert notification.content == {"task_id": str(task.pk)}


def test_editing_notifies_only_the_newly_mentioned_member(
    client: APIClient, author: OrganizationMember, task: Task
) -> None:
    bob = _active_member(author.organization, "bob@example.com")
    cid = _active_member(author.organization, "cid@example.com")
    created = client.post(_project_url(task), {"content": f"@[member:{bob.pk}]"}, format="json")
    url = f"/api/annotation/organizations/{author.organization_id}/comments/{created.data['id']}/"

    content = f"@[member:{bob.pk}] @[member:{cid.pk}]"
    edited = client.patch(url, {"content": content}, format="json")

    assert edited.status_code == status.HTTP_200_OK
    assert list(
        Notification.objects.order_by("id").values_list("recipient_id", "activity_log_entry__action")
    ) == [(bob.pk, "created"), (cid.pk, "updated")]
    assert Notification.objects.get(recipient=cid).content == {"project_id": str(task.project_id)}


def test_requires_login(task: Task) -> None:
    assert APIClient().get(_task_url(task)).status_code == status.HTTP_401_UNAUTHORIZED
