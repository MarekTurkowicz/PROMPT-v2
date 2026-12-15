from dataclasses import replace

from app.notification.core.domain.entities.notification import Notification
from app.notification.core.domain.notification_list import NotificationListPage
from app.organization.core.domain.entities.organization_member import OrganizationMember
from app.organization.core.domain.enums.member_status import MemberStatus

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

    def get_notifications_list(self, member_id: int, limit: int, offset: int) -> NotificationListPage:
        return NotificationListPage(items=(), total=0)

    def get_unseen_notifications_count(self, member_id: int) -> int:
        return sum(
            1
            for notification in self.notifications.values()
            if notification.recipient_id == member_id and not notification.is_seen
        )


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
