import pytest

from app.access.core.domain.exceptions import NotOrganizationMemberError
from app.activity.core.domain.entities.activity_log import ActivityLog
from app.activity.core.domain.enums.activity_action import ActivityAction
from app.activity.core.domain.enums.entity_type import EntityType
from app.notification.core.application.get_notification_list_use_case import (
    GetNotificationListUseCase,
)
from app.notification.core.domain.entities.notification import Notification
from app.notification.core.domain.notification_list import NotificationListItem
from app.notification.core.ports.api.queries.get_notification_list_query import (
    GetNotificationListQuery,
)
from app.shared.core.domain.entity_list_page import EntityListPage
from app.shared.core.ports.api.actor import Actor
from app.tests.application.notification_fakes import (
    AUTHORIZER,
    FakeMemberRepository,
    InMemoryNotificationRepository,
)

ORGANIZATION_ID = 7
USER_ID = 12
MEMBER_ID = 5
ITEM = NotificationListItem(
    Notification(1, 100, MEMBER_ID, {"group_name": "Backend"}),
    ActivityLog(100, ORGANIZATION_ID, 3, EntityType.MEMBER_GROUP, 9, ActivityAction.ADDED_TO_GROUP),
)


class FakeNotificationRepository(InMemoryNotificationRepository):
    def __init__(self) -> None:
        super().__init__()
        self.requests: list[tuple[int, int, int]] = []

    def get_notifications_list(
        self, member_id: int, limit: int, offset: int
    ) -> EntityListPage[NotificationListItem]:
        self.requests.append((member_id, limit, offset))
        return EntityListPage(items=(ITEM,), total=1)


@pytest.fixture
def repository() -> FakeNotificationRepository:
    return FakeNotificationRepository()


def test_the_member_gets_their_own_notifications_page(repository: FakeNotificationRepository) -> None:
    use_case = GetNotificationListUseCase(repository, FakeMemberRepository({USER_ID: MEMBER_ID}), AUTHORIZER)

    page = use_case.execute(
        Actor(USER_ID, is_superuser=False), GetNotificationListQuery(ORGANIZATION_ID, 10, 20)
    )

    assert page == EntityListPage(items=(ITEM,), total=1)
    assert repository.requests == [(MEMBER_ID, 10, 20)]


def test_a_user_outside_the_organization_is_refused(repository: FakeNotificationRepository) -> None:
    use_case = GetNotificationListUseCase(repository, FakeMemberRepository({}), AUTHORIZER)

    with pytest.raises(NotOrganizationMemberError):
        use_case.execute(Actor(USER_ID, is_superuser=True), GetNotificationListQuery(ORGANIZATION_ID))
    assert repository.requests == []
