from pathlib import Path

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from pytest_django.fixtures import Settings
from rest_framework import status
from rest_framework.response import Response
from rest_framework.test import APIClient

from app.annotation.adapter.inbound.django.upload_view import MAX_UPLOAD_REQUEST_SIZE
from app.annotation.adapter.outbound.relational_db.repositories.attachment_repository import (
    AttachmentRepository,
)
from app.annotation.core.domain.entities.attachment import Attachment as AttachmentEntity
from app.models import (
    Attachment,
    Comment,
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

PERMISSIONS = ["get_attachment_list", "create_attachment", "download_attachment", "delete_attachment"]


@pytest.fixture(autouse=True)
def media_root(settings: Settings, tmp_path: Path) -> Path:
    settings.MEDIA_ROOT = tmp_path
    return tmp_path


def _grant(member: OrganizationMember, *permissions: str) -> None:
    role = Role.objects.create(
        organization=member.organization,
        name=permissions[0],
        permissions=[f"annotation.{permission}" for permission in permissions],
    )
    RoleAssignment.objects.create(role=role, member=member)


def _member(organization: Organization, email: str, first_name: str) -> OrganizationMember:
    user = User.objects.create_user(email=email, first_name=first_name, last_name="Lee")
    return OrganizationMember.objects.create(organization=organization, user=user, status="active")


def _client(member: OrganizationMember) -> APIClient:
    client = APIClient()
    client.force_authenticate(user=member.user)
    return client


@pytest.fixture
def uploader() -> OrganizationMember:
    member = _member(Organization.objects.create(name="Acme"), "ann@example.com", "Ann")
    _grant(member, *PERMISSIONS)
    return member


@pytest.fixture
def client(uploader: OrganizationMember) -> APIClient:
    return _client(uploader)


@pytest.fixture
def task(uploader: OrganizationMember) -> Task:
    organization = uploader.organization
    project = Project.objects.create(organization=organization, owner=uploader, name="Alpha")
    task_status = TaskStatus.objects.create(organization=organization, name="Todo", category="todo")
    return Task.objects.create(project=project, status=task_status, title="Task", priority=3)


def _list_url(task: Task) -> str:
    return f"/api/annotation/organizations/{task.project.organization_id}/tasks/{task.pk}/attachments/"


def _url(organization_id: int, attachment_id: int) -> str:
    return f"/api/annotation/organizations/{organization_id}/attachments/{attachment_id}/"


def _upload(
    client: APIClient, task: Task, name: str = "faktura maj.pdf", content: bytes = b"PDF"
) -> Response:
    # The browser's content type is wrong on purpose: it must be ignored.
    file = SimpleUploadedFile(name, content, content_type="text/html")
    response: Response = client.post(_list_url(task), {"file": file}, format="multipart")
    return response


def _stored_files(media_root: Path) -> list[Path]:
    return [path for path in media_root.rglob("*") if path.is_file()]


def test_uploads_lists_and_downloads(
    client: APIClient, uploader: OrganizationMember, task: Task, media_root: Path
) -> None:
    created = _upload(client, task)

    assert created.status_code == status.HTTP_201_CREATED
    payload = created.json()
    assert (payload["name"], payload["mime_type"], payload["size_bytes"], payload["uploaded_by_id"]) == (
        "faktura maj.pdf",
        "application/pdf",
        3,
        uploader.pk,
    )
    listed = client.get(_list_url(task))
    assert listed.json() == {
        "items": [{**payload, "uploader_first_name": "Ann", "uploader_last_name": "Lee"}]
    }
    key = Attachment.objects.get().file.name
    assert key is not None and "faktura" not in key
    assert _stored_files(media_root) == [media_root / key]

    download = client.get(_url(uploader.organization_id, payload["id"]) + "download/")
    assert download.status_code == status.HTTP_200_OK
    assert b"".join(download.streaming_content) == b"PDF"
    assert download["Content-Type"] == "application/pdf"
    assert download["Content-Disposition"] == 'attachment; filename="faktura maj.pdf"'
    assert download["X-Content-Type-Options"] == "nosniff"


@pytest.mark.parametrize(("name", "content"), [("page.html", b"x"), ("empty.pdf", b"")])
def test_rejects_invalid_file(
    client: APIClient, task: Task, media_root: Path, name: str, content: bytes
) -> None:
    assert _upload(client, task, name, content).status_code == status.HTTP_400_BAD_REQUEST
    assert not Attachment.objects.exists()
    assert _stored_files(media_root) == []


def test_rejects_a_too_large_request_before_reading_it(uploader: OrganizationMember, task: Task) -> None:
    # Without a CSRF token the request would get 403, if the body was read before the size check.
    client = APIClient(enforce_csrf_checks=True)
    client.force_login(uploader.user)
    file = SimpleUploadedFile("a.pdf", b"x")

    def post(size: int) -> int:
        response = client.post(_list_url(task), {"file": file}, format="multipart", CONTENT_LENGTH=str(size))
        return response.status_code

    assert post(MAX_UPLOAD_REQUEST_SIZE + 1) == status.HTTP_413_REQUEST_ENTITY_TOO_LARGE
    assert post(100) == status.HTTP_403_FORBIDDEN


def test_rejects_a_content_length_that_is_not_a_number(client: APIClient, task: Task) -> None:
    file = SimpleUploadedFile("a.pdf", b"x")

    response = client.post(_list_url(task), {"file": file}, format="multipart", CONTENT_LENGTH="abc")

    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_rejects_a_request_without_a_file(client: APIClient, task: Task) -> None:
    response = client.post(_list_url(task), {}, format="multipart")
    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_removes_the_file_when_the_row_cannot_be_saved(
    client: APIClient, task: Task, media_root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fail(self: AttachmentRepository, attachment: AttachmentEntity) -> AttachmentEntity:
        assert len(_stored_files(media_root)) == 1
        raise RuntimeError("database is down")

    monkeypatch.setattr(AttachmentRepository, "create_obj", fail)

    with pytest.raises(RuntimeError):
        _upload(client, task)
    assert _stored_files(media_root) == []


def test_uploader_deletes_the_attachment_with_its_file(
    client: APIClient, uploader: OrganizationMember, task: Task, media_root: Path
) -> None:
    url = _url(uploader.organization_id, _upload(client, task).data["id"])

    assert client.delete(url).status_code == status.HTTP_204_NO_CONTENT
    assert not Attachment.objects.exists()
    assert _stored_files(media_root) == []
    assert client.delete(url).status_code == status.HTTP_404_NOT_FOUND


def test_only_a_moderator_deletes_a_file_of_another_member(
    client: APIClient, uploader: OrganizationMember, task: Task
) -> None:
    url = _url(uploader.organization_id, _upload(client, task).data["id"])
    other = _member(uploader.organization, "bob@example.com", "Bob")
    _grant(other, "delete_attachment")

    assert _client(other).delete(url).status_code == status.HTTP_403_FORBIDDEN
    assert Attachment.objects.exists()

    _grant(other, "moderate_attachments")
    assert _client(other).delete(url).status_code == status.HTTP_204_NO_CONTENT


def test_another_organization_does_not_see_the_attachment(
    client: APIClient, uploader: OrganizationMember, task: Task
) -> None:
    attachment_id = _upload(client, task).data["id"]
    stranger = _member(Organization.objects.create(name="Other"), "eve@example.com", "Eve")
    _grant(stranger, *PERMISSIONS)
    eve = _client(stranger)
    url = _url(stranger.organization_id, attachment_id)

    assert eve.get(url + "download/").status_code == status.HTTP_404_NOT_FOUND
    assert eve.delete(url).status_code == status.HTTP_404_NOT_FOUND
    foreign_task = f"/api/annotation/organizations/{stranger.organization_id}/tasks/{task.pk}/attachments/"
    assert eve.get(foreign_task).status_code == status.HTTP_404_NOT_FOUND
    file = SimpleUploadedFile("a.pdf", b"x")
    assert eve.post(foreign_task, {"file": file}, format="multipart").status_code == (
        status.HTTP_404_NOT_FOUND
    )
    download_url = _url(uploader.organization_id, attachment_id) + "download/"
    assert APIClient().get(download_url).status_code == status.HTTP_401_UNAUTHORIZED


def test_every_action_requires_its_permission(
    client: APIClient, uploader: OrganizationMember, task: Task
) -> None:
    url = _url(uploader.organization_id, _upload(client, task).data["id"])
    guest = _client(_member(uploader.organization, "gus@example.com", "Gus"))

    responses = [
        guest.get(_list_url(task)),
        _upload(guest, task),
        guest.get(url + "download/"),
        guest.delete(url),
    ]
    assert {response.status_code for response in responses} == {status.HTTP_403_FORBIDDEN}


def test_missing_file_on_disk_is_not_found(
    client: APIClient, uploader: OrganizationMember, task: Task, media_root: Path
) -> None:
    attachment_id = _upload(client, task).data["id"]
    for path in _stored_files(media_root):
        path.unlink()

    response = client.get(_url(uploader.organization_id, attachment_id) + "download/")

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.data["code"] == "annotation.stored_file_not_found"


def test_superuser_outside_the_organization_cannot_upload(task: Task, media_root: Path) -> None:
    client = APIClient()
    client.force_authenticate(user=User.objects.create_superuser("root@example.com", "secret-pass"))

    response = _upload(client, task)

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert response.data["code"] == "annotation.not_active_member"
    assert _stored_files(media_root) == []


def _upload_to_comment(client: APIClient, comment: Comment, organization_id: int, name: str) -> Response:
    url = f"/api/annotation/organizations/{organization_id}/comments/{comment.pk}/attachments/"
    response: Response = client.post(url, {"file": SimpleUploadedFile(name, b"PDF")}, format="multipart")
    return response


@pytest.mark.parametrize("on_task", [True, False])
def test_comment_files_are_listed_and_deleted_with_the_thread(
    client: APIClient, uploader: OrganizationMember, task: Task, media_root: Path, on_task: bool
) -> None:
    _grant(uploader, "get_comment_list", "delete_comment")
    organization_id = uploader.organization_id
    target = {"task": task} if on_task else {"project": task.project}
    root = Comment.objects.create(author=uploader, content="Root", **target)
    reply = Comment.objects.create(author=uploader, content="Reply", parent=root, **target)
    other = Comment.objects.create(author=uploader, content="Other", **target)

    created = [
        _upload_to_comment(client, comment, organization_id, f"{comment.content}.pdf")
        for comment in (root, reply, other)
    ]

    assert {response.status_code for response in created} == {status.HTTP_201_CREATED}
    path = f"tasks/{task.pk}" if on_task else f"projects/{task.project_id}"
    threads = client.get(f"/api/annotation/organizations/{organization_id}/{path}/comments/").json()
    assert threads["items"][0]["attachments"] == [created[0].json()]
    assert threads["items"][0]["replies"][0]["attachments"] == [created[1].json()]
    assert client.get(_list_url(task)).json() == {"items": []}

    deleted = client.delete(f"/api/annotation/organizations/{organization_id}/comments/{root.pk}/")

    assert deleted.status_code == status.HTTP_204_NO_CONTENT
    remaining = Attachment.objects.get()
    assert remaining.comment_id == other.pk
    assert _stored_files(media_root) == [media_root / str(remaining.file.name)]


@pytest.mark.parametrize("on_task", [True, False])
def test_downloads_a_comment_file(
    client: APIClient, uploader: OrganizationMember, task: Task, on_task: bool
) -> None:
    target = {"task": task} if on_task else {"project": task.project}
    comment = Comment.objects.create(author=uploader, content="Hi", **target)
    created = _upload_to_comment(client, comment, uploader.organization_id, "a.pdf")

    download = client.get(_url(uploader.organization_id, created.data["id"]) + "download/")

    assert b"".join(download.streaming_content) == b"PDF"


def test_only_the_author_attaches_files_to_a_comment(
    client: APIClient, uploader: OrganizationMember, task: Task, media_root: Path
) -> None:
    other = _member(uploader.organization, "bob@example.com", "Bob")
    comment = Comment.objects.create(author=other, content="Bob", task=task)

    response = _upload_to_comment(client, comment, uploader.organization_id, "a.pdf")
    unknown = _upload_to_comment(client, comment, uploader.organization_id + 1, "a.pdf")

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert unknown.status_code == status.HTTP_404_NOT_FOUND
    assert _stored_files(media_root) == []
