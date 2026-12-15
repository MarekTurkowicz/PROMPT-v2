import pytest

from app.activity.core.domain.entities.activity_log import ActivityLog
from app.activity.core.domain.enums.activity_action import ActivityAction
from app.activity.core.domain.enums.entity_type import EntityType
from app.notification.core.application.send_notification_use_case import SendNotificationUseCase
from app.notification.core.domain.entities.notification import Notification
from app.notification.core.ports.api.commands.send_notification_command import (
    SendNotificationCommand,
)

AUTHOR_ID = 5
RECIPIENT_ID = 7
ENTRY = ActivityLog(1, 10, AUTHOR_ID, EntityType.TASK, 42, ActivityAction.ASSIGNED)
CONTENT = {"title": "Przypisano ci zadanie", "body": "Raport"}


class FakeNotificationRepository:
    def __init__(self) -> None:
        self.notifications: list[Notification] = []

    def create_notification(self, notification: Notification) -> Notification:
        self.notifications.append(notification)
        return notification


@pytest.fixture
def repository() -> FakeNotificationRepository:
    return FakeNotificationRepository()


@pytest.fixture
def use_case(repository: FakeNotificationRepository) -> SendNotificationUseCase:
    return SendNotificationUseCase(repository)


def test_the_recipient_gets_a_notification_about_the_entry(
    use_case: SendNotificationUseCase, repository: FakeNotificationRepository
) -> None:
    use_case.execute(SendNotificationCommand(ENTRY, RECIPIENT_ID, CONTENT))

    [notification] = repository.notifications
    assert (notification.activity_log_entry_id, notification.recipient_id, notification.content) == (
        ENTRY.id,
        RECIPIENT_ID,
        CONTENT,
    )


def test_the_author_is_not_notified(
    use_case: SendNotificationUseCase, repository: FakeNotificationRepository
) -> None:
    assert use_case.execute(SendNotificationCommand(ENTRY, AUTHOR_ID, CONTENT)) is None
    assert repository.notifications == []


def test_a_system_entry_notifies_the_recipient(
    use_case: SendNotificationUseCase, repository: FakeNotificationRepository
) -> None:
    system_entry = ActivityLog(2, 10, None, EntityType.TASK, 42, ActivityAction.REMINDER_SENT)

    use_case.execute(SendNotificationCommand(system_entry, RECIPIENT_ID, CONTENT))

    assert [notification.recipient_id for notification in repository.notifications] == [RECIPIENT_ID]


def test_the_entry_must_be_saved_first(use_case: SendNotificationUseCase) -> None:
    unsaved = ActivityLog(None, 10, AUTHOR_ID, EntityType.TASK, 42, ActivityAction.ASSIGNED)

    with pytest.raises(ValueError):
        use_case.execute(SendNotificationCommand(unsaved, RECIPIENT_ID, CONTENT))
