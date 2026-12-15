from datetime import UTC, datetime

import pytest

from app.notification.core.application.mark_all_notifications_use_case import MarkAllNotificationsUseCase
from app.notification.core.application.mark_notifications_use_case import MarkNotificationsUseCase
from app.notification.core.domain.entities.notification import Notification
from app.notification.core.domain.enums.notification_action_enum import NotificationActionEnum
from app.notification.core.domain.exceptions import NotOrganizationMemberError
from app.notification.core.ports.api.commands.mark_all_notifications_command import (
    MarkAllNotificationsCommand,
)
from app.notification.core.ports.api.commands.mark_notifications_command import (
    MarkNotificationsCommand,
)
from app.shared.core.domain.exceptions import InvalidValueError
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
NOW = datetime(2026, 12, 15, tzinfo=UTC)


@pytest.fixture
def repository() -> InMemoryNotificationRepository:
    return InMemoryNotificationRepository(
        [
            Notification(1, 100, MEMBER_ID),
            Notification(2, 101, MEMBER_ID, seen_at=NOW, read_at=NOW),
            Notification(3, 100, OTHER_MEMBER_ID),
        ]
    )


def states(repository: InMemoryNotificationRepository) -> dict[int, tuple[bool, bool]]:
    return {key: (item.is_seen, item.is_read) for key, item in repository.notifications.items()}


def mark(
    repository: InMemoryNotificationRepository, ids: set[int], action: NotificationActionEnum
) -> list[int]:
    command = MarkNotificationsCommand(ORGANIZATION_ID, frozenset(ids), action)
    return MarkNotificationsUseCase(repository, MEMBERS).execute(ACTOR, command)


def mark_all(repository: InMemoryNotificationRepository, action: NotificationActionEnum) -> list[int]:
    command = MarkAllNotificationsCommand(ORGANIZATION_ID, action)
    return MarkAllNotificationsUseCase(repository, MEMBERS).execute(ACTOR, command)


def test_reading_chosen_notifications_returns_only_the_member_ids(
    repository: InMemoryNotificationRepository,
) -> None:
    assert mark(repository, {1, 2, 3, 99}, NotificationActionEnum.READ) == [1, 2]
    assert states(repository) == {1: (True, True), 2: (True, True), 3: (False, False)}


def test_unreading_chosen_notifications_keeps_them_seen(repository: InMemoryNotificationRepository) -> None:
    assert mark(repository, {2}, NotificationActionEnum.UNREAD) == [2]
    assert states(repository)[2] == (True, False)


def test_chosen_notifications_cannot_be_marked_seen(repository: InMemoryNotificationRepository) -> None:
    with pytest.raises(InvalidValueError):
        mark(repository, {1}, NotificationActionEnum.SEEN)


def test_seeing_all_returns_the_ids_that_changed(repository: InMemoryNotificationRepository) -> None:
    assert mark_all(repository, NotificationActionEnum.SEEN) == [1]
    assert states(repository) == {1: (True, False), 2: (True, True), 3: (False, False)}


def test_unseeing_all_brings_back_only_unread_notifications(
    repository: InMemoryNotificationRepository,
) -> None:
    mark_all(repository, NotificationActionEnum.SEEN)

    assert mark_all(repository, NotificationActionEnum.UNSEEN) == [1]
    assert states(repository) == {1: (False, False), 2: (True, True), 3: (False, False)}


def test_reading_all_marks_only_the_member_unread_notifications(
    repository: InMemoryNotificationRepository,
) -> None:
    assert mark_all(repository, NotificationActionEnum.READ) == [1]
    assert states(repository) == {1: (True, True), 2: (True, True), 3: (False, False)}


def test_all_notifications_cannot_be_marked_unread(repository: InMemoryNotificationRepository) -> None:
    with pytest.raises(InvalidValueError):
        mark_all(repository, NotificationActionEnum.UNREAD)


def test_a_user_outside_the_organization_cannot_mark(repository: InMemoryNotificationRepository) -> None:
    command = MarkAllNotificationsCommand(ORGANIZATION_ID, NotificationActionEnum.SEEN)
    with pytest.raises(NotOrganizationMemberError):
        MarkAllNotificationsUseCase(repository, FakeMemberRepository({})).execute(ACTOR, command)
