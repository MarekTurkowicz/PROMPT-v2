import pytest

from app.activity.core.domain.entities.activity_log import ActivityLog
from app.activity.core.domain.enums.activity_action import ActivityAction
from app.activity.core.domain.enums.entity_type import EntityType
from app.notification.core.application.create_notification_use_case import CreateNotificationUseCase
from app.notification.core.domain.entities.notification import Notification
from app.tests.application.notification_fakes import InMemoryNotificationRepository

AUTHOR_ID = 5
RECIPIENT_ID = 7
ENTRY = ActivityLog(1, 10, AUTHOR_ID, EntityType.TASK, 42, ActivityAction.ASSIGNED)
PARAMS = {"task_title": "Raport"}


class FakeNotificationRepository(InMemoryNotificationRepository):
    def create_notification(self, notification: Notification) -> Notification:
        self.created.append(notification)
        return notification

    def __init__(self) -> None:
        super().__init__()
        self.created: list[Notification] = []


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

    [notification] = repository.created
    assert (notification.activity_log_entry_id, notification.recipient_id, notification.content) == (
        ENTRY.id,
        RECIPIENT_ID,
        PARAMS,
    )


def test_the_author_is_not_notified(
    use_case: CreateNotificationUseCase, repository: FakeNotificationRepository
) -> None:
    assert use_case.execute(ENTRY, AUTHOR_ID, PARAMS) is None
    assert repository.created == []


def test_a_system_entry_notifies_the_recipient(
    use_case: CreateNotificationUseCase, repository: FakeNotificationRepository
) -> None:
    system_entry = ActivityLog(2, 10, None, EntityType.TASK, 42, ActivityAction.REMINDER_SENT)

    use_case.execute(system_entry, RECIPIENT_ID, PARAMS)

    assert [notification.recipient_id for notification in repository.created] == [RECIPIENT_ID]


def test_the_entry_must_be_saved_first(use_case: CreateNotificationUseCase) -> None:
    unsaved = ActivityLog(None, 10, AUTHOR_ID, EntityType.TASK, 42, ActivityAction.ASSIGNED)

    with pytest.raises(ValueError):
        use_case.execute(unsaved, RECIPIENT_ID, PARAMS)
