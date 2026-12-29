from datetime import UTC, datetime

import pytest

from app.organization.core.domain.entities.organization_member import OrganizationMember
from app.organization.core.domain.enums.member_status import MemberStatus
from app.organization.core.domain.exceptions import InvitationNotPendingError

NOW = datetime(2026, 12, 1, tzinfo=UTC)


def _member(status: MemberStatus) -> OrganizationMember:
    return OrganizationMember(id=1, user_id=2, organization_id=3, status=status, phone="555")


def test_accepting_activates_the_member_with_the_date() -> None:
    accepted = _member(MemberStatus.INVITED).accept_invitation(NOW)

    assert (accepted.status, accepted.joined_at, accepted.phone) == (MemberStatus.ACTIVE, NOW, "555")


def test_declining_marks_the_member_as_left_without_a_join_date() -> None:
    declined = _member(MemberStatus.INVITED).decline_invitation()

    assert (declined.status, declined.joined_at) == (MemberStatus.LEFT, None)


@pytest.mark.parametrize("status", [MemberStatus.ACTIVE, MemberStatus.SUSPENDED, MemberStatus.LEFT])
def test_only_an_invited_member_can_answer(status: MemberStatus) -> None:
    member = _member(status)

    with pytest.raises(InvitationNotPendingError):
        member.accept_invitation(NOW)
    with pytest.raises(InvitationNotPendingError):
        member.decline_invitation()
