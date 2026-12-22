import pytest
from rest_framework import status
from rest_framework.response import Response
from rest_framework.test import APIRequestFactory, force_authenticate

from app.organization.adapter.inbound.django.organization_member_view import (
    OrganizationMemberView,
    OwnMemberProfileView,
)
from app.organization.core.domain.entities.organization_member import OrganizationMember
from app.organization.core.domain.enums.member_status import MemberStatus
from app.organization.core.domain.member_list import MemberListItem
from app.organization.core.ports.api.commands.member_profile_changes import MemberProfileChanges
from app.organization.core.ports.api.commands.update_member_profile_command import (
    UpdateMemberProfileCommand,
)
from app.organization.core.ports.api.commands.update_own_member_profile_command import (
    UpdateOwnMemberProfileCommand,
)
from app.organization.core.ports.api.queries.get_organization_member_query import (
    GetOrganizationMemberQuery,
)
from app.organization.core.ports.api.queries.get_own_member_profile_query import GetOwnMemberProfileQuery
from app.shared.core.ports.api.actor import Actor
from app.shared.core.ports.api.unset import UNSET

ITEM = MemberListItem(
    member=OrganizationMember(id=2, user_id=9, organization_id=4, status=MemberStatus.ACTIVE, phone="555"),
    first_name="Jan",
    last_name="Nowak",
    account_email="jan@example.com",
)


class AuthenticatedUser:
    is_authenticated = True
    pk = 9
    is_superuser = False


class UseCaseFake:
    def __init__(self) -> None:
        self.argument: object = None

    def execute(self, actor: Actor, argument: object) -> MemberListItem:
        self.argument = argument
        return ITEM


def _call(view: object, method: str, body: dict[str, object] | None, **kwargs: int) -> Response:
    request = getattr(APIRequestFactory(), method)("/api/organization/4/members/2/", body, format="json")
    force_authenticate(request, user=AuthenticatedUser())
    response = view(request, **kwargs)  # type: ignore[operator]
    assert isinstance(response, Response)
    return response


def test_get_returns_the_member() -> None:
    fake = UseCaseFake()
    response = _call(
        OrganizationMemberView.as_view(get_organization_member=fake),
        "get",
        None,
        organization_id=4,
        member_id=2,
    )
    assert response.status_code == status.HTTP_200_OK
    assert response.data["id"] == 2
    assert response.data["phone"] == "555"
    assert fake.argument == GetOrganizationMemberQuery(4, 2)


def test_patch_sends_only_the_given_fields_and_blank_clears() -> None:
    fake = UseCaseFake()
    view = OrganizationMemberView.as_view(update_member_profile=fake)
    response = _call(view, "patch", {"phone": "", "job_title": "Lider"}, organization_id=4, member_id=2)
    assert response.status_code == status.HTTP_200_OK
    assert fake.argument == UpdateMemberProfileCommand(
        4, 2, MemberProfileChanges(email=UNSET, phone=None, job_title="Lider", avatar_url=UNSET)
    )


@pytest.mark.parametrize("body", [{}, {"email": "not-an-email"}, {"avatar_url": "not a url"}])
def test_patch_rejects_an_invalid_body(body: dict[str, object]) -> None:
    fake = UseCaseFake()
    view = OrganizationMemberView.as_view(update_member_profile=fake)
    response = _call(view, "patch", body, organization_id=4, member_id=2)
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert fake.argument is None


def test_own_profile_patch_uses_the_logged_in_member() -> None:
    fake = UseCaseFake()
    view = OwnMemberProfileView.as_view(update_own_member_profile=fake)
    response = _call(view, "patch", {"phone": "777"}, organization_id=4)
    assert response.status_code == status.HTTP_200_OK
    assert fake.argument == UpdateOwnMemberProfileCommand(4, MemberProfileChanges(phone="777"))


def test_own_profile_get_returns_the_logged_in_member() -> None:
    fake = UseCaseFake()
    view = OwnMemberProfileView.as_view(get_own_member_profile=fake)
    response = _call(view, "get", None, organization_id=4)
    assert response.status_code == status.HTTP_200_OK
    assert response.data["id"] == 2
    assert fake.argument == GetOwnMemberProfileQuery(4)
