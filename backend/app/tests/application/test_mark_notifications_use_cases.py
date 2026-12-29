from datetime import UTC, datetime

import pytest

from app.access.core.domain.exceptions import NotOrganizationMemberError
from app.notification.core.application.mark_all_notifications_as_read_use_case import (
    MarkAllNotificationsAsReadUseCase,
)
from app.notification.core.application.mark_notifications_use_case import MarkNotificationsUseCase
from app.notification.core.domain.entities.notification import Notification
from app.notification.core.domain.enums.notification_action_enum import NotificationActionEnum
from app.notification.core.ports.api.commands.mark_all_notifications_as_read_command import (
    MarkAllNotificationsAsReadCommand,
)
from app.notification.core.ports.api.commands.mark_notifications_command import (
    MarkNotificationsCommand,
)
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

ACTOR = Actor(USER_ID, is_superuser=False)
MEMBERS = FakeMemberRepository({USER_ID: MEMBER_ID})
NOW = datetime(2026, 12, 15, tzinfo=UTC)


@pytest.fixture
def repository() -> InMemoryNotificationRepository:
    return InMemoryNotificationRepository(
        [
            Notification(1, 100, MEMBER_ID),
            Notification(2, 101, MEMBER_ID, read_at=NOW),
            Notification(3, 100, OTHER_MEMBER_ID),
        ]
    )


def states(repository: InMemoryNotificationRepository) -> dict[int, bool]:
    return {key: item.is_read for key, item in repository.notifications.items()}


def mark(
    repository: InMemoryNotificationRepository, ids: set[int], action: NotificationActionEnum
) -> list[int]:
    command = MarkNotificationsCommand(ORGANIZATION_ID, frozenset(ids), action)
    return MarkNotificationsUseCase(repository, MEMBERS, AUTHORIZER).execute(ACTOR, command)


def mark_all(repository: InMemoryNotificationRepository) -> int:
    command = MarkAllNotificationsAsReadCommand(ORGANIZATION_ID)
    return MarkAllNotificationsAsReadUseCase(repository, MEMBERS, AUTHORIZER).execute(ACTOR, command)


def test_reading_chosen_notifications_returns_only_the_member_ids(
    repository: InMemoryNotificationRepository,
) -> None:
    assert mark(repository, {1, 2, 3, 99}, NotificationActionEnum.READ) == [1, 2]
    assert states(repository) == {1: True, 2: True, 3: False}


def test_chosen_notifications_can_be_marked_unread(repository: InMemoryNotificationRepository) -> None:
    assert mark(repository, {2}, NotificationActionEnum.UNREAD) == [2]
    assert not states(repository)[2]


def test_reading_all_marks_only_the_member_unread_notifications(
    repository: InMemoryNotificationRepository,
) -> None:
    assert mark_all(repository) == 1
    assert states(repository) == {1: True, 2: True, 3: False}


def test_a_user_outside_the_organization_cannot_mark(repository: InMemoryNotificationRepository) -> None:
    command = MarkAllNotificationsAsReadCommand(ORGANIZATION_ID)
    with pytest.raises(NotOrganizationMemberError):
        MarkAllNotificationsAsReadUseCase(repository, FakeMemberRepository({}), AUTHORIZER).execute(
            ACTOR, command
        )
