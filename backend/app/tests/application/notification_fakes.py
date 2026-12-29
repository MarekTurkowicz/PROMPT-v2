from collections.abc import Callable
from dataclasses import replace
from datetime import datetime

from app.access.core.application.authorizer import Authorizer
from app.access.core.domain.entities.organization_access import OrganizationAccess
from app.notification.core.domain.entities.notification import Notification
from app.notification.core.domain.notification_list import NotificationListItem
from app.organization.core.domain.entities.organization_member import OrganizationMember
from app.organization.core.domain.enums.member_status import MemberStatus
from app.organization.core.domain.member_list import MemberListItem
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


class FakeMemberRepository:
    def __init__(self, members: dict[int, int], status: MemberStatus = MemberStatus.ACTIVE) -> None:
        self.members = members
        self.status = status

    def exists(self, organization_id: int, user_id: int) -> bool:
        return user_id in self.members

    def get_by_id(self, member_id: int) -> OrganizationMember | None:
        raise AssertionError

    def get_member_by_user_id(self, organization_id: int, user_id: int) -> OrganizationMember | None:
        member_id = self.members.get(user_id)
        if member_id is None:
            return None
        return OrganizationMember(member_id, user_id, organization_id, self.status)

    def get_member_page_for_organization(
        self,
        organization_id: int,
        search: str | None,
        status: MemberStatus | None,
        limit: int,
        offset: int,
    ) -> EntityListPage[MemberListItem]:
        raise AssertionError

    def create_obj(self, member_entity: OrganizationMember) -> OrganizationMember:
        return member_entity


class FakeAccessRepository:
    def __init__(self, is_organization_active: bool = True) -> None:
        self.is_organization_active = is_organization_active

    def get_organization_access(self, user_id: int, organization_id: int) -> OrganizationAccess:
        return OrganizationAccess(True, frozenset(), self.is_organization_active)


AUTHORIZER = Authorizer(FakeAccessRepository())
