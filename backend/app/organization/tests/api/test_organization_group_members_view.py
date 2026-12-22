import pytest
from rest_framework import status
from rest_framework.response import Response
from rest_framework.test import APIRequestFactory, force_authenticate

from app.organization.adapter.inbound.django.organization_group_members_view import (
    OrganizationGroupMembersView,
)
from app.organization.core.domain.enums.group_member_skip_reason import GroupMemberSkipReason
from app.organization.core.domain.group_members_result import (
    AddGroupMembersResult,
    RemoveGroupMembersResult,
    SkippedGroupMember,
)
from app.organization.core.ports.api.commands.add_members_to_group_command import (
    AddMembersToGroupCommand,
)
from app.organization.core.ports.api.commands.remove_members_from_group_command import (
    RemoveMembersFromGroupCommand,
)
from app.shared.core.domain.constants import BULK_IDS_MAX, ID_MAX
from app.shared.core.ports.api.actor import Actor

URL = "/api/organization/4/groups/2/members/"


class AuthenticatedUser:
    is_authenticated = True
    pk = 7
    is_superuser = False


class UseCaseFake:
    def __init__(self, result: object = None) -> None:
        self.result = result
        self.argument: object = None

    def execute(self, actor: Actor, argument: object) -> object:
        self.argument = argument
        return self.result


def _post(body: dict[str, object]) -> tuple[Response, UseCaseFake]:
    fake = UseCaseFake(
        AddGroupMembersResult(
            added_member_ids=(11, 12),
            skipped=(SkippedGroupMember(13, GroupMemberSkipReason.INACTIVE_MEMBER),),
        )
    )
    request = APIRequestFactory().post(URL, body, format="json")
    force_authenticate(request, user=AuthenticatedUser())
    response = OrganizationGroupMembersView.as_view(add_members_to_group=fake)(
        request, organization_id=4, group_id=2
    )
    assert isinstance(response, Response)
    return response, fake


def _delete(query: str) -> tuple[Response, UseCaseFake]:
    fake = UseCaseFake(
        RemoveGroupMembersResult(
            removed_member_ids=(11,),
            skipped=(SkippedGroupMember(12, GroupMemberSkipReason.NOT_IN_GROUP),),
        )
    )
    request = APIRequestFactory().delete(f"{URL}?{query}")
    force_authenticate(request, user=AuthenticatedUser())
    view = OrganizationGroupMembersView.as_view(remove_members_from_group=fake)
    response = view(request, organization_id=4, group_id=2)
    assert isinstance(response, Response)
    return response, fake


def test_post_returns_the_added_and_the_skipped_members() -> None:
    response, fake = _post({"member_ids": [11, 12, 13]})
    assert response.status_code == status.HTTP_200_OK
    assert response.data == {
        "added_member_ids": [11, 12],
        "skipped": [{"member_id": 13, "reason": "inactive_member"}],
    }
    assert fake.argument == AddMembersToGroupCommand(4, 2, (11, 12, 13))


@pytest.mark.parametrize(
    "body", [{}, {"member_ids": []}, {"member_ids": [0]}, {"member_ids": list(range(1, BULK_IDS_MAX + 2))}]
)
def test_post_rejects_an_invalid_body(body: dict[str, object]) -> None:
    response, fake = _post(body)
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert fake.argument is None


def test_delete_returns_the_removed_and_the_skipped_members() -> None:
    response, fake = _delete("member_ids=11, 12,13")
    assert response.status_code == status.HTTP_200_OK
    assert response.data == {
        "removed_member_ids": [11],
        "skipped": [{"member_id": 12, "reason": "not_in_group"}],
    }
    assert fake.argument == RemoveMembersFromGroupCommand(4, 2, (11, 12, 13))


def test_delete_accepts_repeated_query_params() -> None:
    _, fake = _delete("member_ids=11&member_ids=12,13")
    assert fake.argument == RemoveMembersFromGroupCommand(4, 2, (11, 12, 13))


@pytest.mark.parametrize(
    "query",
    ["", "member_ids=", "member_ids=a,2", "member_ids=0", "member_ids=-1", f"member_ids={ID_MAX + 1}"],
)
def test_delete_rejects_invalid_ids(query: str) -> None:
    response, fake = _delete(query)
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert fake.argument is None
