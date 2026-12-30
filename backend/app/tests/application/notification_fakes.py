from collections.abc import Callable
from dataclasses import replace
from datetime import datetime

from app.notification.core.domain.entities.notification import Notification
from app.notification.core.domain.notification_list import NotificationListItem
from app.organization.core.domain.entities.organization_member import OrganizationMember
from app.organization.core.domain.enums.member_status import MemberStatus
from app.organization.tests.fakes import OrganizationMemberRepositoryFake
from app.shared.core.domain.entity_list_page import EntityListPage

ORGANIZATION_ID = 7
USER_ID = 12
MEMBER_ID = 5
OTHER_MEMBER_ID = 6


class InMemoryNotificationRepository:
    def __init__(self, notifications: list[Notification] | None = None) -> None:
        self.notifications = {
            notification.id: notification
            for notification in notifications or []
            if notification.id is not None
        }

    def create_notification(self, notification: Notification) -> Notification:
        new_id = len(self.notifications) + 1
        self.notifications[new_id] = replace(notification, id=new_id)
        return self.notifications[new_id]

    def get_notifications_list(
        self, member_id: int, limit: int, offset: int
    ) -> EntityListPage[NotificationListItem]:
        return EntityListPage(items=(), total=0)

    def get_unread_notifications_count(self, member_id: int) -> int:
        return sum(
            1
            for notification in self.notifications.values()
            if notification.recipient_id == member_id and not notification.is_read
        )

    def mark_notifications_as_read(
        self, member_id: int, notification_ids: frozenset[int], read_at: datetime
    ) -> list[int]:
        return self._update(
            lambda notification: (
                notification.id in notification_ids and notification.recipient_id == member_id
            ),
            lambda notification: replace(notification, read_at=notification.read_at or read_at),
        )

    def mark_notifications_as_unread(self, member_id: int, notification_ids: frozenset[int]) -> list[int]:
        return self._update(
            lambda notification: (
                notification.id in notification_ids and notification.recipient_id == member_id
            ),
            lambda notification: replace(notification, read_at=None),
        )

    def mark_all_notifications_as_read(self, member_id: int, read_at: datetime) -> int:
        changed = self._update(
            lambda notification: notification.recipient_id == member_id and not notification.is_read,
            lambda notification: replace(notification, read_at=read_at),
        )
        return len(changed)

    def _update(
        self, matches: Callable[[Notification], bool], change: Callable[[Notification], Notification]
    ) -> list[int]:
        matching = sorted(key for key, notification in self.notifications.items() if matches(notification))
        for key in matching:
            self.notifications[key] = change(self.notifications[key])
        return matching


class FakeMemberRepository(OrganizationMemberRepositoryFake):
    def __init__(self, members: dict[int, int], status: MemberStatus = MemberStatus.ACTIVE) -> None:
        super().__init__(
            OrganizationMember(member_id, user_id, ORGANIZATION_ID, status)
            for user_id, member_id in members.items()
        )
