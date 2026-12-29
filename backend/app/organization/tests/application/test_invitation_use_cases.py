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
from app.organization.tests.fakes import OrganizationMemberRepositoryFake, OrganizationRepositoryFake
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


def _accept(
    actor: Actor, members: OrganizationMemberRepositoryFake, organization: Organization = ORGANIZATION
) -> OrganizationMember:
    use_case = AcceptInvitationUseCase(OrganizationRepositoryFake(organization), members)
    return use_case.execute(actor, AcceptInvitationCommand(3))


def _decline(actor: Actor, members: OrganizationMemberRepositoryFake) -> OrganizationMember:
    use_case = DeclineInvitationUseCase(OrganizationRepositoryFake(ORGANIZATION), members)
    return use_case.execute(actor, DeclineInvitationCommand(3))


def test_the_invited_user_accepts() -> None:
    members = OrganizationMemberRepositoryFake([INVITED])

    member = _accept(INVITEE, members)

    assert members.members == [member]
    assert member.status is MemberStatus.ACTIVE
    assert member.joined_at is not None


def test_the_invited_user_declines() -> None:
    members = OrganizationMemberRepositoryFake([INVITED])

    member = _decline(INVITEE, members)

    assert members.members == [member]
    assert member.status is MemberStatus.LEFT


@pytest.mark.parametrize("is_superuser", [False, True])
def test_nobody_else_can_answer_the_invitation(is_superuser: bool) -> None:
    members = OrganizationMemberRepositoryFake([INVITED])
    other = Actor(user_id=9, is_superuser=is_superuser)

    with pytest.raises(InvitationNotFoundError):
        _accept(other, members)
    with pytest.raises(InvitationNotFoundError):
        _decline(other, members)
    assert members.members == [INVITED]


def test_a_blocked_organization_cannot_be_joined() -> None:
    members = OrganizationMemberRepositoryFake([INVITED])

    with pytest.raises(InvitationNotFoundError):
        _accept(INVITEE, members, replace(ORGANIZATION, is_active=False))
    assert members.members == [INVITED]


def test_an_answered_invitation_is_not_saved_again() -> None:
    suspended = replace(INVITED, status=MemberStatus.SUSPENDED)
    members = OrganizationMemberRepositoryFake([suspended])

    with pytest.raises(InvitationNotPendingError):
        _accept(INVITEE, members)
    assert members.members == [suspended]
