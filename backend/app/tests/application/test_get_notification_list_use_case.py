import pytest

from app.activity.core.domain.entities.activity_log import ActivityLog
from app.activity.core.domain.enums.activity_action import ActivityAction
from app.activity.core.domain.enums.entity_type import EntityType
from app.notification.core.application.get_notification_list_use_case import (
    GetNotificationListUseCase,
)
from app.notification.core.domain.entities.notification import Notification
from app.notification.core.domain.exceptions import NotOrganizationMemberError
from app.notification.core.domain.notification_list import NotificationListItem, NotificationListPage
from app.notification.core.ports.api.queries.get_notification_list_query import (
    GetNotificationListQuery,
)
from app.organization.core.domain.entities.organization_member import OrganizationMember
from app.organization.core.domain.enums.member_status import MemberStatus
from app.shared.core.ports.api.actor import Actor

ORGANIZATION_ID = 7
USER_ID = 12
MEMBER_ID = 5
ITEM = NotificationListItem(
    Notification(1, 100, MEMBER_ID, {"group_name": "Backend"}),
    ActivityLog(100, ORGANIZATION_ID, 3, EntityType.MEMBER_GROUP, 9, ActivityAction.ADDED_TO_GROUP),
)


class FakeNotificationRepository:
    def __init__(self) -> None:
        self.requests: list[tuple[int, int, int]] = []

    def create_notification(self, notification: Notification) -> Notification:
        return notification

    def get_notifications_list(self, member_id: int, limit: int, offset: int) -> NotificationListPage:
        self.requests.append((member_id, limit, offset))
        return NotificationListPage(items=(ITEM,), total=1)

    def get_unseen_notifications_count(self, member_id: int) -> int:
        return 0


class FakeMemberRepository:
    def __init__(self, members: dict[int, int]) -> None:
        self.members = members

    def exists(self, organization_id: int, user_id: int) -> bool:
        return user_id in self.members

    def get_member_by_user_id(self, organization_id: int, user_id: int) -> OrganizationMember | None:
        member_id = self.members.get(user_id)
        if member_id is None:
            return None
        return OrganizationMember(member_id, user_id, organization_id, MemberStatus.ACTIVE)

    def create_obj(self, member_entity: OrganizationMember) -> OrganizationMember:
        return member_entity


@pytest.fixture
def repository() -> FakeNotificationRepository:
    return FakeNotificationRepository()


def test_the_member_gets_their_own_notifications_page(repository: FakeNotificationRepository) -> None:
    use_case = GetNotificationListUseCase(repository, FakeMemberRepository({USER_ID: MEMBER_ID}))

    page = use_case.execute(
        Actor(USER_ID, is_superuser=False), GetNotificationListQuery(ORGANIZATION_ID, 10, 20)
    )

    assert page == NotificationListPage(items=(ITEM,), total=1)
    assert repository.requests == [(MEMBER_ID, 10, 20)]


def test_a_user_outside_the_organization_is_refused(repository: FakeNotificationRepository) -> None:
    use_case = GetNotificationListUseCase(repository, FakeMemberRepository({}))

    with pytest.raises(NotOrganizationMemberError):
        use_case.execute(Actor(USER_ID, is_superuser=True), GetNotificationListQuery(ORGANIZATION_ID))
    assert repository.requests == []
