from dataclasses import replace

import pytest

from app.organization.core.application.accept_invitation_use_case import AcceptInvitationUseCase
from app.organization.core.application.decline_invitation_use_case import DeclineInvitationUseCase
from app.organization.core.domain.entities.organization import Organization
from app.organization.core.domain.entities.organization_member import OrganizationMember
from app.organization.core.domain.enums.member_status import MemberStatus
from app.organization.core.domain.exceptions import InvitationNotFoundError, InvitationNotPendingError
from app.organization.core.domain.value_objects.organization_settings import OrganizationSettings
from app.organization.core.ports.api.commands.accept_invitation_command import AcceptInvitationCommand
from app.organization.core.ports.api.commands.decline_invitation_command import DeclineInvitationCommand
from app.shared.core.ports.api.actor import Actor

ORGANIZATION = Organization(
    id=3,
    name="Acme",
    tax_id=None,
    is_active=True,
    settings=OrganizationSettings(timezone="Europe/Warsaw", currency="PLN", priority_levels=None),
)
INVITED = OrganizationMember(id=1, user_id=2, organization_id=3, status=MemberStatus.INVITED)
INVITEE = Actor(user_id=2, is_superuser=False)


class OrganizationRepositoryFake:
    def __init__(self, organization: Organization) -> None:
        self.organization = organization

    def get_by_id(self, organization_id: int) -> Organization | None:
        return self.organization if organization_id == self.organization.id else None


class MemberRepositoryFake:
    def __init__(self, member: OrganizationMember) -> None:
        self.member = member

    def get_member_by_user_id(self, organization_id: int, user_id: int) -> OrganizationMember | None:
        key = (self.member.organization_id, self.member.user_id)
        return self.member if key == (organization_id, user_id) else None

    def update_status(self, member_entity: OrganizationMember) -> None:
        self.member = member_entity


def _accept(
    actor: Actor, members: MemberRepositoryFake, organization: Organization = ORGANIZATION
) -> OrganizationMember:
    use_case = AcceptInvitationUseCase(OrganizationRepositoryFake(organization), members)  # type: ignore[arg-type]
    return use_case.execute(actor, AcceptInvitationCommand(3))


def _decline(actor: Actor, members: MemberRepositoryFake) -> OrganizationMember:
    use_case = DeclineInvitationUseCase(OrganizationRepositoryFake(ORGANIZATION), members)  # type: ignore[arg-type]
    return use_case.execute(actor, DeclineInvitationCommand(3))


def test_the_invited_user_accepts() -> None:
    members = MemberRepositoryFake(INVITED)

    member = _accept(INVITEE, members)

    assert member == members.member
    assert member.status is MemberStatus.ACTIVE
    assert member.joined_at is not None


def test_the_invited_user_declines() -> None:
    members = MemberRepositoryFake(INVITED)

    assert _decline(INVITEE, members) == members.member
    assert members.member.status is MemberStatus.LEFT


@pytest.mark.parametrize("is_superuser", [False, True])
def test_nobody_else_can_answer_the_invitation(is_superuser: bool) -> None:
    members = MemberRepositoryFake(INVITED)
    other = Actor(user_id=9, is_superuser=is_superuser)

    with pytest.raises(InvitationNotFoundError):
        _accept(other, members)
    with pytest.raises(InvitationNotFoundError):
        _decline(other, members)
    assert members.member == INVITED


def test_a_blocked_organization_cannot_be_joined() -> None:
    members = MemberRepositoryFake(INVITED)

    with pytest.raises(InvitationNotFoundError):
        _accept(INVITEE, members, replace(ORGANIZATION, is_active=False))
    assert members.member == INVITED


def test_an_answered_invitation_is_not_saved_again() -> None:
    suspended = replace(INVITED, status=MemberStatus.SUSPENDED)
    members = MemberRepositoryFake(suspended)

    with pytest.raises(InvitationNotPendingError):
        _accept(INVITEE, members)
    assert members.member == suspended
