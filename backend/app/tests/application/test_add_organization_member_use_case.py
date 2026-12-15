from collections.abc import Sequence
from datetime import datetime

from app.access.core.application.authorizer import Authorizer
from app.access.core.domain.entities.organization_access import OrganizationAccess
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.activity.core.domain.activity_log_list import ActivityLogListPage
from app.activity.core.domain.entities.activity_log import ActivityLog
from app.activity.core.domain.enums.activity_action import ActivityAction
from app.activity.core.domain.enums.entity_type import EntityType
from app.activity.core.ports.api.queries.get_activity_list_query import GetActivityListQuery
from app.notification.core.application.notification_service import NotificationService
from app.notification.core.domain.entities.notification import Notification
from app.notification.core.domain.enums.notification_reason_enum import NotificationReasonEnum
from app.organization.core.application.add_organization_member_use_case import (
    AddOrganizationMemberUseCase,
)
from app.organization.core.domain.entities.organization import Organization
from app.organization.core.domain.entities.organization_member import OrganizationMember
from app.organization.core.domain.enums.member_status import MemberStatus
from app.organization.core.domain.value_objects.organization_settings import OrganizationSettings
from app.organization.core.ports.api.commands.add_organization_member_command import (
    AddOrganizationMemberCommand,
)
from app.shared.core.ports.api.actor import Actor

ORGANIZATION_ID = 7
INVITER_USER_ID = 12
INVITER_MEMBER_ID = 5
INVITED_USER_ID = 30
INVITED_MEMBER_ID = 9


class FakeOrganizationRepository:
    def get_all_ids(self) -> list[int]:
        return [ORGANIZATION_ID]

    def exists_by_tax_id(self, tax_id: str) -> bool:
        return False

    def create_obj(self, organization_entity: Organization) -> Organization:
        return organization_entity

    def update_obj(self, organization_entity: Organization) -> Organization:
        return organization_entity

    def get_by_id(self, organization_id: int) -> Organization | None:
        settings = OrganizationSettings(timezone=None, currency=None, priority_levels=None)
        return Organization(organization_id, "Acme", None, True, settings)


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
        return OrganizationMember(
            INVITED_MEMBER_ID, member_entity.user_id, member_entity.organization_id, member_entity.status
        )


class FakeUserRepository:
    def exists_by_id(self, user_id: int) -> bool:
        return True


class FakeActivityLogRepository:
    def __init__(self) -> None:
        self.entries: list[ActivityLog] = []

    def create_log_entry(self, entry: ActivityLog) -> ActivityLog:
        saved = ActivityLog(
            100, entry.organization_id, entry.actor_id, entry.entity_type, entry.entity_id, entry.action
        )
        self.entries.append(saved)
        return saved

    def get_list(self, query: GetActivityListQuery) -> ActivityLogListPage:
        return ActivityLogListPage(items=tuple(self.entries), total=len(self.entries))

    def delete_older_than(self, organization_id: int, cutoff: datetime) -> int:
        return 0


class FakeNotificationRepository:
    def __init__(self) -> None:
        self.notifications: list[Notification] = []

    def create_many_notifications_in_one_query(
        self, notifications: Sequence[Notification]
    ) -> list[Notification]:
        self.notifications.extend(notifications)
        return list(notifications)


class FakeAccessRepository:
    def get_organization_access(self, user_id: int, organization_id: int) -> OrganizationAccess:
        return OrganizationAccess(
            is_active_member=True, permissions=frozenset({PermissionEnum.ADD_ORGANIZATION_MEMBER})
        )


def invite(
    actor: Actor, members: dict[int, int]
) -> tuple[OrganizationMember, FakeActivityLogRepository, FakeNotificationRepository]:
    log = FakeActivityLogRepository()
    notifications = FakeNotificationRepository()
    use_case = AddOrganizationMemberUseCase(
        organization_repository=FakeOrganizationRepository(),
        member_repository=FakeMemberRepository(members),
        user_repository=FakeUserRepository(),
        activity_log_repository=log,
        notification_service=NotificationService(notifications),
        authorizer=Authorizer(FakeAccessRepository()),
    )
    member = use_case.execute(actor, AddOrganizationMemberCommand(ORGANIZATION_ID, INVITED_USER_ID))
    return member, log, notifications


def test_inviting_logs_the_invitation_by_the_inviting_member() -> None:
    member, log, _ = invite(Actor(INVITER_USER_ID, is_superuser=False), {INVITER_USER_ID: INVITER_MEMBER_ID})

    [entry] = log.entries
    assert (entry.organization_id, entry.actor_id) == (ORGANIZATION_ID, INVITER_MEMBER_ID)
    assert (entry.entity_type, entry.entity_id, entry.action) == (
        EntityType.ORGANIZATION_MEMBER,
        member.id,
        ActivityAction.INVITED,
    )


def test_only_the_invited_member_is_notified_without_the_inviter_name() -> None:
    _, _, notifications = invite(
        Actor(INVITER_USER_ID, is_superuser=False), {INVITER_USER_ID: INVITER_MEMBER_ID}
    )

    [notification] = notifications.notifications
    assert (notification.recipient_id, notification.activity_log_entry_id, notification.reason) == (
        INVITED_MEMBER_ID,
        100,
        NotificationReasonEnum.ACTIVITY,
    )
    assert notification.content == {
        "title": "Zaproszenie do organizacji",
        "body": "Zaproszono cię do organizacji Acme.",
    }


def test_a_superuser_outside_the_organization_invites_without_an_actor() -> None:
    _, log, notifications = invite(Actor(1, is_superuser=True), {})

    assert log.entries[0].actor_id is None
    assert [notification.recipient_id for notification in notifications.notifications] == [INVITED_MEMBER_ID]
