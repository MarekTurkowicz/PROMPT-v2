from collections.abc import Sequence

import pytest

from app.activity.core.domain.entities.activity_log import ActivityLog
from app.activity.core.domain.enums.activity_action import ActivityAction
from app.activity.core.domain.enums.entity_type import EntityType
from app.notification.core.application.notification_service import NotificationService
from app.notification.core.domain.entities.notification import Notification
from app.notification.core.domain.enums.notification_reason_enum import NotificationReasonEnum

AUTHOR_ID = 5
ENTRY = ActivityLog(1, 10, AUTHOR_ID, EntityType.TASK, 42, ActivityAction.ASSIGNED)
CONTENT = {"title": "Przypisano ci zadanie", "body": "Raport", "link": "/tasks/42"}


class FakeNotificationRepository:
    def __init__(self) -> None:
        self.calls: list[list[Notification]] = []

    def create_many_notifications_in_one_query(
        self, notifications: Sequence[Notification]
    ) -> list[Notification]:
        self.calls.append(list(notifications))
        return list(notifications)


@pytest.fixture
def repository() -> FakeNotificationRepository:
    return FakeNotificationRepository()


@pytest.fixture
def service(repository: FakeNotificationRepository) -> NotificationService:
    return NotificationService(repository)


def test_every_recipient_gets_one_notification_in_one_call(
    service: NotificationService, repository: FakeNotificationRepository
) -> None:
    sent = service.send_notifications(ENTRY, [7, 8, 7], NotificationReasonEnum.ACTIVITY, CONTENT)

    assert [notification.recipient_id for notification in sent] == [7, 8]
    assert len(repository.calls) == 1
    assert all(
        (notification.activity_log_entry_id, notification.reason, notification.content)
        == (ENTRY.id, NotificationReasonEnum.ACTIVITY, CONTENT)
        for notification in sent
    )


def test_the_author_is_not_notified(service: NotificationService) -> None:
    sent = service.send_notifications(ENTRY, [AUTHOR_ID, 7], NotificationReasonEnum.ACTIVITY, CONTENT)

    assert [notification.recipient_id for notification in sent] == [7]


def test_no_recipients_means_no_query(
    service: NotificationService, repository: FakeNotificationRepository
) -> None:
    assert service.send_notifications(ENTRY, [AUTHOR_ID], NotificationReasonEnum.ACTIVITY, CONTENT) == []
    assert repository.calls == []


def test_a_system_entry_notifies_everyone(service: NotificationService) -> None:
    system_entry = ActivityLog(2, 10, None, EntityType.TASK, 42, ActivityAction.REMINDER_SENT)

    sent = service.send_notifications(system_entry, [5, 7], NotificationReasonEnum.REMINDER, CONTENT)

    assert [notification.recipient_id for notification in sent] == [5, 7]


def test_the_entry_must_be_saved_first(service: NotificationService) -> None:
    unsaved = ActivityLog(None, 10, AUTHOR_ID, EntityType.TASK, 42, ActivityAction.ASSIGNED)

    with pytest.raises(ValueError):
        service.send_notifications(unsaved, [7], NotificationReasonEnum.ACTIVITY, CONTENT)
