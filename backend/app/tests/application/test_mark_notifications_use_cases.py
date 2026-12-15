from datetime import UTC, datetime

import pytest

from app.notification.core.application.mark_all_notifications_as_read_use_case import (
    MarkAllNotificationsAsReadUseCase,
)
from app.notification.core.application.mark_all_notifications_as_seen_use_case import (
    MarkAllNotificationsAsSeenUseCase,
)
from app.notification.core.application.mark_all_notifications_as_unseen_use_case import (
    MarkAllNotificationsAsUnseenUseCase,
)
from app.notification.core.application.mark_notification_as_read_use_case import (
    MarkNotificationAsReadUseCase,
)
from app.notification.core.application.mark_notification_as_unread_use_case import (
    MarkNotificationAsUnreadUseCase,
)
from app.notification.core.domain.entities.notification import Notification
from app.notification.core.domain.exceptions import NotificationNotFoundError, NotOrganizationMemberError
from app.shared.core.ports.api.actor import Actor
from app.tests.application.notification_fakes import (
    MEMBER_ID,
    ORGANIZATION_ID,
    OTHER_MEMBER_ID,
    USER_ID,
    FakeMemberRepository,
    InMemoryNotificationRepository,
)

ACTOR = Actor(USER_ID, is_superuser=False)
MEMBERS = FakeMemberRepository({USER_ID: MEMBER_ID})


@pytest.fixture
def repository() -> InMemoryNotificationRepository:
    return InMemoryNotificationRepository(
        [
            Notification(1, 100, MEMBER_ID),
            Notification(2, 101, MEMBER_ID),
            Notification(3, 100, OTHER_MEMBER_ID),
        ]
    )


def states(repository: InMemoryNotificationRepository) -> dict[int, tuple[bool, bool]]:
    return {key: (item.is_seen, item.is_read) for key, item in repository.notifications.items()}


def test_marking_all_as_seen_clears_only_the_member_bell(repository: InMemoryNotificationRepository) -> None:
    MarkAllNotificationsAsSeenUseCase(repository, MEMBERS).execute(ACTOR, ORGANIZATION_ID)

    assert states(repository) == {1: (True, False), 2: (True, False), 3: (False, False)}


def test_a_user_outside_the_organization_cannot_mark(repository: InMemoryNotificationRepository) -> None:
    with pytest.raises(NotOrganizationMemberError):
        MarkAllNotificationsAsSeenUseCase(repository, FakeMemberRepository({})).execute(
            ACTOR, ORGANIZATION_ID
        )


def test_undoing_seen_keeps_read_notifications_seen() -> None:
    now = datetime(2026, 12, 15, tzinfo=UTC)
    repository = InMemoryNotificationRepository(
        [
            Notification(1, 100, MEMBER_ID, seen_at=now),
            Notification(2, 101, MEMBER_ID, seen_at=now, read_at=now),
            Notification(3, 100, OTHER_MEMBER_ID, seen_at=now),
        ]
    )

    MarkAllNotificationsAsUnseenUseCase(repository, MEMBERS).execute(ACTOR, ORGANIZATION_ID)

    assert states(repository) == {1: (False, False), 2: (True, True), 3: (True, False)}


def test_reading_one_notification_also_marks_it_seen(repository: InMemoryNotificationRepository) -> None:
    MarkNotificationAsReadUseCase(repository, MEMBERS).execute(ACTOR, ORGANIZATION_ID, 1)

    assert states(repository) == {1: (True, True), 2: (False, False), 3: (False, False)}


def test_another_member_notification_is_not_found(repository: InMemoryNotificationRepository) -> None:
    with pytest.raises(NotificationNotFoundError):
        MarkNotificationAsReadUseCase(repository, MEMBERS).execute(ACTOR, ORGANIZATION_ID, 3)
    assert states(repository)[3] == (False, False)


def test_unreading_keeps_the_notification_seen() -> None:
    now = datetime(2026, 12, 15, tzinfo=UTC)
    repository = InMemoryNotificationRepository([Notification(1, 100, MEMBER_ID, seen_at=now, read_at=now)])

    MarkNotificationAsUnreadUseCase(repository, MEMBERS).execute(ACTOR, ORGANIZATION_ID, 1)

    assert states(repository) == {1: (True, False)}


def test_unreading_a_missing_notification_is_not_found(repository: InMemoryNotificationRepository) -> None:
    with pytest.raises(NotificationNotFoundError):
        MarkNotificationAsUnreadUseCase(repository, MEMBERS).execute(ACTOR, ORGANIZATION_ID, 99)


def test_reading_all_marks_only_the_member_notifications(repository: InMemoryNotificationRepository) -> None:
    MarkAllNotificationsAsReadUseCase(repository, MEMBERS).execute(ACTOR, ORGANIZATION_ID)

    assert states(repository) == {1: (True, True), 2: (True, True), 3: (False, False)}
