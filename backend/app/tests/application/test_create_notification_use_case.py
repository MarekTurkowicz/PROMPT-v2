import pytest

from app.activity.core.domain.entities.activity_log import ActivityLog
from app.activity.core.domain.enums.activity_action import ActivityAction
from app.activity.core.domain.enums.entity_type import EntityType
from app.notification.core.application.create_notification_use_case import CreateNotificationUseCase
from app.notification.core.domain.entities.notification import Notification
from app.notification.core.domain.notification_list import NotificationListPage

AUTHOR_ID = 5
RECIPIENT_ID = 7
ENTRY = ActivityLog(1, 10, AUTHOR_ID, EntityType.TASK, 42, ActivityAction.ASSIGNED)
PARAMS = {"task_title": "Raport"}


class FakeNotificationRepository:
    def __init__(self) -> None:
        self.notifications: list[Notification] = []

    def create_notification(self, notification: Notification) -> Notification:
        self.notifications.append(notification)
        return notification

    def get_notifications_list(self, member_id: int, limit: int, offset: int) -> NotificationListPage:
        return NotificationListPage(items=(), total=0)

    def get_unseen_notifications_count(self, member_id: int) -> int:
        return 0


@pytest.fixture
def repository() -> FakeNotificationRepository:
    return FakeNotificationRepository()


@pytest.fixture
def use_case(repository: FakeNotificationRepository) -> CreateNotificationUseCase:
    return CreateNotificationUseCase(repository)


def test_the_recipient_gets_a_notification_about_the_entry(
    use_case: CreateNotificationUseCase, repository: FakeNotificationRepository
) -> None:
    use_case.execute(ENTRY, RECIPIENT_ID, PARAMS)

    [notification] = repository.notifications
    assert (notification.activity_log_entry_id, notification.recipient_id, notification.content) == (
        ENTRY.id,
        RECIPIENT_ID,
        PARAMS,
    )


def test_the_author_is_not_notified(
    use_case: CreateNotificationUseCase, repository: FakeNotificationRepository
) -> None:
    assert use_case.execute(ENTRY, AUTHOR_ID, PARAMS) is None
    assert repository.notifications == []


def test_a_system_entry_notifies_the_recipient(
    use_case: CreateNotificationUseCase, repository: FakeNotificationRepository
) -> None:
    system_entry = ActivityLog(2, 10, None, EntityType.TASK, 42, ActivityAction.REMINDER_SENT)

    use_case.execute(system_entry, RECIPIENT_ID, PARAMS)

    assert [notification.recipient_id for notification in repository.notifications] == [RECIPIENT_ID]


def test_the_entry_must_be_saved_first(use_case: CreateNotificationUseCase) -> None:
    unsaved = ActivityLog(None, 10, AUTHOR_ID, EntityType.TASK, 42, ActivityAction.ASSIGNED)

    with pytest.raises(ValueError):
        use_case.execute(unsaved, RECIPIENT_ID, PARAMS)
