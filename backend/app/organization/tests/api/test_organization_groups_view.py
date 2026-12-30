from datetime import UTC, datetime

import pytest
from rest_framework import status
from rest_framework.response import Response
from rest_framework.test import APIRequestFactory, force_authenticate

from app.organization.adapter.inbound.django.organization_groups_view import (
    OrganizationGroupsView,
    OrganizationGroupView,
)
from app.organization.core.domain.entities.member_group import MemberGroup
from app.organization.core.ports.api.commands.create_group_command import CreateGroupCommand
from app.organization.core.ports.api.commands.delete_group_command import DeleteGroupCommand
from app.organization.core.ports.api.commands.update_group_command import UpdateGroupCommand
from app.organization.core.ports.api.queries.get_group_list_query import GetGroupListQuery
from app.shared.core.ports.api.actor import Actor
from app.shared.core.ports.api.unset import UNSET

GROUP = MemberGroup(
    id=2,
    organization_id=4,
    name="Zespół A",
    parent_id=1,
    description="Backend",
    created_at=datetime(2026, 1, 2, tzinfo=UTC),
)
PAYLOAD = {
    "id": 2,
    "parent_id": 1,
    "name": "Zespół A",
    "description": "Backend",
    "created_at": "2026-01-02T00:00:00+00:00",
}


class AuthenticatedUser:
    is_authenticated = True
    pk = 7
    is_superuser = False


class UseCaseFake:
    def __init__(self, result: object = None) -> None:
        self.result = result
        self.actor: Actor | None = None
        self.argument: object = None

    def execute(self, actor: Actor, argument: object) -> object:
        self.actor = actor
        self.argument = argument
        return self.result


def _call(view: object, method: str, url: str, body: dict[str, object] | None, **kwargs: int) -> Response:
    factory = APIRequestFactory()
    request = getattr(factory, method)(url, body, format="json")
    force_authenticate(request, user=AuthenticatedUser())
    response = view(request, **kwargs)  # type: ignore[operator]
    assert isinstance(response, Response)
    return response


def test_list_returns_the_groups() -> None:
    fake = UseCaseFake([GROUP])
    view = OrganizationGroupsView.as_view(get_group_list=fake)
    response = _call(view, "get", "/api/organization/4/groups/", None, organization_id=4)
    assert response.status_code == status.HTTP_200_OK
    assert response.data == {"items": [PAYLOAD]}
    assert fake.argument == GetGroupListQuery(organization_id=4)
    assert fake.actor == Actor(user_id=7, is_superuser=False)


def test_create_returns_the_new_group() -> None:
    fake = UseCaseFake(GROUP)
    view = OrganizationGroupsView.as_view(create_group=fake)
    body = {"name": "Zespół A", "description": "  ", "parent_id": 1}
    response = _call(view, "post", "/api/organization/4/groups/", body, organization_id=4)
    assert response.status_code == status.HTTP_201_CREATED
    assert response.data == PAYLOAD
    assert fake.argument == CreateGroupCommand(
        organization_id=4, name="Zespół A", description=None, parent_id=1
    )


@pytest.mark.parametrize("body", [{}, {"name": ""}, {"name": "A", "parent_id": 0}])
def test_create_rejects_an_invalid_body(body: dict[str, object]) -> None:
    fake = UseCaseFake(GROUP)
    view = OrganizationGroupsView.as_view(create_group=fake)
    response = _call(view, "post", "/api/organization/4/groups/", body, organization_id=4)
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert fake.argument is None


def test_patch_sends_only_the_given_fields() -> None:
    fake = UseCaseFake(GROUP)
    view = OrganizationGroupView.as_view(update_group=fake)
    response = _call(
        view, "patch", "/api/organization/4/groups/2/", {"parent_id": None}, organization_id=4, group_id=2
    )
    assert response.status_code == status.HTTP_200_OK
    assert fake.argument == UpdateGroupCommand(
        organization_id=4, group_id=2, name=UNSET, description=UNSET, parent_id=None
    )


def test_patch_with_an_empty_body_is_rejected() -> None:
    fake = UseCaseFake(GROUP)
    view = OrganizationGroupView.as_view(update_group=fake)
    response = _call(view, "patch", "/api/organization/4/groups/2/", {}, organization_id=4, group_id=2)
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert fake.argument is None


def test_delete_returns_no_content() -> None:
    fake = UseCaseFake()
    view = OrganizationGroupView.as_view(delete_group=fake)
    response = _call(view, "delete", "/api/organization/4/groups/2/", None, organization_id=4, group_id=2)
    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert fake.argument == DeleteGroupCommand(organization_id=4, group_id=2)


def test_requires_authentication() -> None:
    fake = UseCaseFake([GROUP])
    view = OrganizationGroupsView.as_view(get_group_list=fake)
    response = view(APIRequestFactory().get("/api/organization/4/groups/"), organization_id=4)
    assert isinstance(response, Response)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert fake.argument is None
