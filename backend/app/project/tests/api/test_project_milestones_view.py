import pytest
from rest_framework import status
from rest_framework.test import APIClient

from app.access.adapter.outbound.relational_db.models.role import Role
from app.access.adapter.outbound.relational_db.models.role_assignment import RoleAssignment
from app.access.adapter.outbound.relational_db.models.user import User
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.activity.adapter.outbound.relational_db.models.activity_log import ActivityLog
from app.organization.adapter.outbound.relational_db.models.organization import Organization
from app.organization.adapter.outbound.relational_db.models.organization_member import (
    OrganizationMember,
)
from app.organization.core.domain.enums.member_status import MemberStatus
from app.project.adapter.outbound.relational_db.models.project import Project


def _setup(*permissions: PermissionEnum) -> tuple[APIClient, str, OrganizationMember]:
    organization = Organization.objects.create(name="Acme")
    user = User.objects.create_user(email="pm@example.com", password="secret-pass")
    member = OrganizationMember.objects.create(
        organization=organization, user=user, status=MemberStatus.ACTIVE
    )
    role = Role.objects.create(organization=organization, name="pm", permissions=list(permissions))
    RoleAssignment.objects.create(role=role, member=member)
    project = Project.objects.create(organization=organization, owner=member, name="Alpha")
    client = APIClient()
    client.force_authenticate(user=user)
    url = f"/api/project/organizations/{organization.pk}/projects/{project.pk}/milestones/"
    return client, url, member


@pytest.mark.django_db
def test_creates_lists_updates_and_deletes_milestone() -> None:
    client, url, member = _setup(PermissionEnum.GET_MILESTONES, PermissionEnum.MANAGE_MILESTONES)

    created = client.post(url, {"name": " Design ", "due_date": "2026-03-01"}, format="json")
    assert created.status_code == status.HTTP_201_CREATED
    milestone_id = created.data["id"]
    expected = {
        "id": milestone_id,
        "project_id": created.data["project_id"],
        "name": "Design",
        "status": "planned",
        "due_date": "2026-03-01",
        "position": 0,
    }
    assert created.data == expected

    listed = client.get(url)
    assert listed.status_code == status.HTTP_200_OK
    assert listed.data == {
        "items": [{**expected, "done_tasks": 0, "total_tasks": 0, "progress": 0}],
        "total": 1,
        "offset": 0,
        "limit": 50,
    }

    updated = client.patch(f"{url}{milestone_id}/", {"status": "active", "due_date": None}, format="json")
    assert updated.status_code == status.HTTP_200_OK
    assert updated.data == {**expected, "status": "active", "due_date": None}

    deleted = client.delete(f"{url}{milestone_id}/")
    assert deleted.status_code == status.HTTP_204_NO_CONTENT
    assert client.get(url).data["total"] == 0

    log = ActivityLog.objects.filter(entity_type="milestone", entity_id=milestone_id).order_by("id")
    assert [(entry.action, entry.actor_id) for entry in log] == [
        ("created", member.pk),
        ("updated", member.pk),
        ("deleted", member.pk),
    ]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "body",
    [{}, {"name": ""}, {"name": "a" * 201}, {"name": "A", "status": "x"}, {"name": "A", "position": -1}],
)
def test_create_rejects_invalid_body(body: dict[str, object]) -> None:
    client, url, _member = _setup(PermissionEnum.MANAGE_MILESTONES)
    assert client.post(url, body, format="json").status_code == status.HTTP_400_BAD_REQUEST
    assert not ActivityLog.objects.exists()


@pytest.mark.django_db
def test_update_rejects_empty_body() -> None:
    client, url, _member = _setup(PermissionEnum.MANAGE_MILESTONES)
    milestone_id = client.post(url, {"name": "A"}, format="json").data["id"]
    response = client.patch(f"{url}{milestone_id}/", {}, format="json")
    assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
def test_unknown_project_or_milestone_is_not_found() -> None:
    client, url, _member = _setup(PermissionEnum.GET_MILESTONES, PermissionEnum.MANAGE_MILESTONES)
    missing_project = url.rsplit("/projects/", 1)[0] + "/projects/999999/milestones/"

    assert client.get(missing_project).status_code == status.HTTP_404_NOT_FOUND
    assert client.delete(f"{url}999999/").status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.django_db
def test_requires_permission_and_authentication() -> None:
    client, url, _member = _setup(PermissionEnum.GET_MILESTONES)

    assert client.post(url, {"name": "A"}, format="json").status_code == status.HTTP_403_FORBIDDEN
    assert APIClient().get(url).status_code == status.HTTP_401_UNAUTHORIZED
