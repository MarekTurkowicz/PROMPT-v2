from collections.abc import Callable
from typing import Any

import pytest
from rest_framework.test import APIClient

from app.access.core.application.authorizer import Authorizer
from app.access.core.domain.entities.organization_access import OrganizationAccess
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.models import (
    Organization,
    OrganizationMember,
    Project,
    Role,
    RoleAssignment,
    Task,
    TaskStatus,
    User,
)
from app.organization.core.domain.entities.organization import Organization as OrganizationEntity
from app.organization.core.domain.value_objects.organization_settings import OrganizationSettings
from app.project.core.domain.enums.status_category import StatusCategory
from app.project.core.domain.value_objects.color import Color
from app.shared.core.domain.value_objects.position import Position
from app.shared.core.ports.api.actor import Actor
from app.task.core.domain.entities.task_status import TaskStatus as TaskStatusEntity
from app.task.tests.fakes import (
    AccessRepositoryFake,
    OrganizationRepositoryFake,
    TaskStatusRepositoryFake,
)

ORGANIZATION_ID = 4

# --- domain and use cases


@pytest.fixture
def make_status() -> Callable[..., TaskStatusEntity]:
    def factory(**overrides: Any) -> TaskStatusEntity:
        fields: dict[str, Any] = {
            "id": 1,
            "organization_id": ORGANIZATION_ID,
            "category": StatusCategory.TODO,
            "name": "Todo",
            "color": Color("#94a3b8"),
            "position": Position(0),
        }
        return TaskStatusEntity(**{**fields, **overrides})

    return factory


@pytest.fixture
def status_repository(make_status: Callable[..., TaskStatusEntity]) -> TaskStatusRepositoryFake:
    return TaskStatusRepositoryFake(
        make_status(id=1, name="Todo", is_default=True),
        make_status(id=2, name="Review", category=StatusCategory.IN_PROGRESS, position=Position(1)),
        make_status(id=3, name="Accepted", category=StatusCategory.DONE, position=Position(2)),
        make_status(id=4, name="Old", position=Position(3), is_active=False),
    )


@pytest.fixture
def organization_repository() -> OrganizationRepositoryFake:
    return OrganizationRepositoryFake(
        OrganizationEntity(
            id=ORGANIZATION_ID,
            name="Acme",
            tax_id=None,
            is_active=True,
            settings=OrganizationSettings(None, None, None),
        )
    )


@pytest.fixture
def actor() -> Actor:
    return Actor(user_id=1, is_superuser=False)


@pytest.fixture
def permissions() -> frozenset[PermissionEnum]:
    """All of them by default; a test overrides the fixture to check a missing permission."""
    return frozenset(PermissionEnum)


@pytest.fixture
def authorizer(permissions: frozenset[PermissionEnum]) -> Authorizer:
    return Authorizer(AccessRepositoryFake(OrganizationAccess(True, permissions)))


# --- database


@pytest.fixture
def organization(db: None) -> Organization:
    return Organization.objects.create(name="Acme")


@pytest.fixture
def other_organization(db: None) -> Organization:
    return Organization.objects.create(name="Other")


@pytest.fixture
def member(organization: Organization) -> OrganizationMember:
    user = User.objects.create_user(email="ann@example.com")
    return OrganizationMember.objects.create(organization=organization, user=user, status="active")


@pytest.fixture
def project(organization: Organization, member: OrganizationMember) -> Project:
    return Project.objects.create(organization=organization, owner=member, name="Alpha")


@pytest.fixture
def create_status(organization: Organization) -> Callable[..., TaskStatus]:
    def create(name: str, category: str = "todo", **fields: Any) -> TaskStatus:
        return TaskStatus.objects.create(
            **{"organization": organization, "name": name, "category": category, **fields}
        )

    return create


@pytest.fixture
def create_task(project: Project) -> Callable[..., Task]:
    def create(title: str, status: TaskStatus | None, **fields: Any) -> Task:
        category = StatusCategory.TODO.value if status is None else status.category
        return Task.objects.create(
            **{
                "project": project,
                "title": title,
                "status": status,
                "status_category": category,
                "priority": 3,
                **fields,
            }
        )

    return create


# --- API


@pytest.fixture
def client(member: OrganizationMember, permissions: frozenset[PermissionEnum]) -> APIClient:
    role = Role.objects.create(
        organization=member.organization, name="Tester", permissions=sorted(permissions)
    )
    RoleAssignment.objects.create(role=role, member=member)
    client = APIClient()
    client.force_authenticate(user=member.user)
    return client


@pytest.fixture
def statuses_url(organization: Organization) -> str:
    return f"/api/task/organizations/{organization.pk}/statuses/"
