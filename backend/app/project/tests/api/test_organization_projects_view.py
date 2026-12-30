from datetime import UTC, date, datetime

import pytest
from rest_framework import status
from rest_framework.response import Response
from rest_framework.test import APIRequestFactory, force_authenticate

from app.project.adapter.inbound.django.project_view import (
    OrganizationProjectsView,
)
from app.project.core.domain.entities.project import Project
from app.project.core.domain.enums.project_status import ProjectStatus
from app.project.core.ports.api.commands.create_project_command import (
    CreateProjectCommand,
)
from app.project.core.ports.api.queries.get_organization_project_list_query import (
    GetOrganizationProjectListQuery,
)
from app.shared.core.domain.constants import PAGE_SIZE_DEFAULT
from app.shared.core.domain.entity_list_page import EntityListPage
from app.shared.core.ports.api.actor import Actor

CREATED_AT = datetime(2026, 1, 10, 9, 30, tzinfo=UTC)
UPDATED_AT = datetime(2026, 1, 12, 14, 0, tzinfo=UTC)


class AuthenticatedUser:
    is_authenticated = True
    pk = 4
    is_superuser = False


class ListProjectsFake:
    def __init__(self, page: EntityListPage[Project]) -> None:
        self.page = page
        self.query: GetOrganizationProjectListQuery | None = None
        self.actor: Actor | None = None

    def execute(self, actor: Actor, query: GetOrganizationProjectListQuery) -> EntityListPage[Project]:
        self.actor = actor
        self.query = query
        return self.page


class CreateProjectFake:
    def __init__(self, project: Project) -> None:
        self.project = project
        self.command: CreateProjectCommand | None = None
        self.actor: Actor | None = None

    def execute(self, actor: Actor, command: CreateProjectCommand) -> Project:
        self.actor = actor
        self.command = command
        return self.project


def _page() -> EntityListPage[Project]:
    return EntityListPage[Project](
        items=(
            Project(
                id=8,
                organization_id=4,
                owner_id=2,
                name="Alpha",
                status=ProjectStatus.ACTIVE,
                description="Opis",
                start_date=date(2026, 2, 1),
                end_date=None,
                created_at=CREATED_AT,
                updated_at=UPDATED_AT,
            ),
        ),
        total=3,
    )


def _get(
    query: dict[str, str],
    user: AuthenticatedUser | None,
    page: EntityListPage[Project],
) -> tuple[Response, ListProjectsFake]:
    fake = ListProjectsFake(page)
    view = OrganizationProjectsView.as_view(get_organization_project_list=fake)
    request = APIRequestFactory().get("/api/project/organizations/4/projects/", query)
    if user is not None:
        force_authenticate(request, user=user)
    response = view(request, organization_id=4)
    assert isinstance(response, Response)
    return response, fake


def test_returns_page_with_limit_and_offset() -> None:
    response, fake = _get({"limit": "2", "offset": "1"}, AuthenticatedUser(), _page())
    assert response.status_code == status.HTTP_200_OK
    assert response.data == {
        "items": [
            {
                "id": 8,
                "owner_id": 2,
                "name": "Alpha",
                "description": "Opis",
                "status": "active",
                "start_date": "2026-02-01",
                "end_date": None,
                "created_at": CREATED_AT,
                "updated_at": UPDATED_AT,
            }
        ],
        "total": 3,
        "offset": 1,
        "limit": 2,
    }
    assert fake.actor == Actor(user_id=4, is_superuser=False)
    assert fake.query == GetOrganizationProjectListQuery(organization_id=4, limit=2, offset=1)


def test_uses_default_page_when_query_is_empty() -> None:
    _response, fake = _get({}, AuthenticatedUser(), EntityListPage[Project](items=(), total=0))
    assert fake.query == GetOrganizationProjectListQuery(
        organization_id=4,
        limit=PAGE_SIZE_DEFAULT,
        offset=0,
    )


@pytest.mark.parametrize("limit", ["0", "101"])
def test_rejects_limit_outside_bounds(limit: str) -> None:
    response, fake = _get({"limit": limit}, AuthenticatedUser(), _page())
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert fake.query is None


def test_requires_authentication() -> None:
    response, fake = _get({}, None, _page())
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert fake.query is None


def test_creates_project() -> None:
    project = Project(
        id=8,
        organization_id=4,
        owner_id=2,
        name="Alpha",
        status=ProjectStatus.ACTIVE,
        description="Opis",
        start_date=date(2026, 2, 1),
        end_date=date(2026, 3, 1),
        created_at=CREATED_AT,
        updated_at=UPDATED_AT,
    )
    fake = CreateProjectFake(project)
    view = OrganizationProjectsView.as_view(create_project=fake)
    request = APIRequestFactory().post(
        "/api/project/organizations/4/projects/",
        {
            "name": "  Alpha  ",
            "description": "Opis",
            "status": "active",
            "owner_id": 2,
            "start_date": "2026-02-01",
            "end_date": "2026-03-01",
        },
        format="json",
    )
    force_authenticate(request, user=AuthenticatedUser())
    response = view(request, organization_id=4)
    assert isinstance(response, Response)
    assert response.status_code == status.HTTP_201_CREATED
    assert response.data == {
        "id": 8,
        "owner_id": 2,
        "name": "Alpha",
        "description": "Opis",
        "status": "active",
        "start_date": "2026-02-01",
        "end_date": "2026-03-01",
        "created_at": CREATED_AT,
        "updated_at": UPDATED_AT,
    }
    assert fake.actor == Actor(user_id=4, is_superuser=False)
    assert fake.command == CreateProjectCommand(
        organization_id=4,
        owner_id=2,
        name="Alpha",
        description="Opis",
        status=ProjectStatus.ACTIVE,
        start_date=date(2026, 2, 1),
        end_date=date(2026, 3, 1),
    )


def test_create_requires_authentication() -> None:
    fake = CreateProjectFake(
        Project(
            id=8,
            organization_id=4,
            owner_id=2,
            name="Alpha",
            status=ProjectStatus.PLANNED,
        )
    )
    view = OrganizationProjectsView.as_view(create_project=fake)
    request = APIRequestFactory().post(
        "/api/project/organizations/4/projects/",
        {"name": "Alpha", "owner_id": 2},
        format="json",
    )
    response = view(request, organization_id=4)
    assert isinstance(response, Response)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert fake.command is None


@pytest.mark.parametrize(
    "body",
    [
        {"name": "Alpha"},
        {"name": "Alpha", "owner_id": 2, "status": "unknown"},
        {"name": "", "owner_id": 2},
    ],
)
def test_create_rejects_invalid_body(body: dict[str, object]) -> None:
    fake = CreateProjectFake(
        Project(id=8, organization_id=4, owner_id=2, name="Alpha", status=ProjectStatus.PLANNED)
    )
    view = OrganizationProjectsView.as_view(create_project=fake)
    request = APIRequestFactory().post("/api/project/organizations/4/projects/", body, format="json")
    force_authenticate(request, user=AuthenticatedUser())
    response = view(request, organization_id=4)
    assert isinstance(response, Response)
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert fake.command is None
