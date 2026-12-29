from datetime import UTC, datetime

import pytest

from app.access.core.domain.exceptions import NotOrganizationMemberError
from app.notification.core.application.get_unread_notification_count_use_case import (
    GetUnreadNotificationCountUseCase,
)
from app.notification.core.domain.entities.notification import Notification
from app.notification.core.ports.api.queries.get_unread_notification_count_query import (
    GetUnreadNotificationCountQuery,
)
from app.organization.core.domain.enums.member_status import MemberStatus
from app.shared.core.ports.api.actor import Actor
from app.tests.application.notification_fakes import (
    AUTHORIZER,
    MEMBER_ID,
    ORGANIZATION_ID,
    OTHER_MEMBER_ID,
    USER_ID,
    FakeMemberRepository,
    InMemoryNotificationRepository,
)

READ = datetime(2026, 12, 15, tzinfo=UTC)
QUERY = GetUnreadNotificationCountQuery(ORGANIZATION_ID)


def test_counts_only_the_member_unread_notifications() -> None:
    repository = InMemoryNotificationRepository(
        [
            Notification(1, 100, MEMBER_ID),
            Notification(2, 101, MEMBER_ID),
            Notification(3, 102, MEMBER_ID, read_at=READ),
            Notification(4, 100, OTHER_MEMBER_ID),
        ]
    )
    use_case = GetUnreadNotificationCountUseCase(
        repository, FakeMemberRepository({USER_ID: MEMBER_ID}), AUTHORIZER
    )

    assert use_case.execute(Actor(USER_ID, is_superuser=False), QUERY) == 2


def test_a_user_outside_the_organization_is_refused() -> None:
    use_case = GetUnreadNotificationCountUseCase(
        InMemoryNotificationRepository(), FakeMemberRepository({}), AUTHORIZER
    )

    with pytest.raises(NotOrganizationMemberError):
        use_case.execute(Actor(USER_ID, is_superuser=False), QUERY)


def test_an_invited_member_sees_the_invitation_notification() -> None:
    repository = InMemoryNotificationRepository([Notification(1, 100, MEMBER_ID)])
    members = FakeMemberRepository({USER_ID: MEMBER_ID}, MemberStatus.INVITED)
    use_case = GetUnreadNotificationCountUseCase(repository, members, AUTHORIZER)

    assert use_case.execute(Actor(USER_ID, is_superuser=False), QUERY) == 1


@pytest.mark.parametrize("status", [MemberStatus.SUSPENDED, MemberStatus.LEFT])
def test_a_suspended_or_former_member_is_refused(status: MemberStatus) -> None:
    members = FakeMemberRepository({USER_ID: MEMBER_ID}, status)
    use_case = GetUnreadNotificationCountUseCase(InMemoryNotificationRepository(), members, AUTHORIZER)

    with pytest.raises(NotOrganizationMemberError):
        use_case.execute(Actor(USER_ID, is_superuser=False), QUERY)
