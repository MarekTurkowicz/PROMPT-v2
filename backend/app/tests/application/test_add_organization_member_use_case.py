from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime

import pytest

from app.access.core.application.authorizer import Authorizer
from app.access.core.domain.entities.organization_access import OrganizationAccess
from app.access.core.domain.entities.user import User
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.activity.core.domain.entities.activity_log import ActivityLog
from app.activity.core.domain.enums.activity_action import ActivityAction
from app.activity.core.domain.enums.entity_type import EntityType
from app.activity.core.ports.api.queries.get_activity_list_query import GetActivityListQuery
from app.notification.core.domain.entities.notification import Notification
from app.organization.core.application.add_organization_member_use_case import (
    AddOrganizationMemberUseCase,
)
from app.organization.core.domain.entities.organization import Organization
from app.organization.core.domain.entities.organization_member import OrganizationMember
from app.organization.core.domain.enums.member_status import MemberStatus
from app.organization.core.domain.exceptions import MemberAlreadyExistsError, UserNotFoundError
from app.organization.core.domain.member_list import MemberListItem
from app.organization.core.domain.value_objects.organization_settings import OrganizationSettings
from app.organization.core.ports.api.commands.add_organization_member_command import (
    AddOrganizationMemberCommand,
)
from app.shared.core.domain.entity_list_page import EntityListPage
from app.shared.core.ports.api.actor import Actor

ORGANIZATION_ID = 7
INVITER_USER_ID = 12
INVITER_MEMBER_ID = 5
INVITED_USER_ID = 30
INVITED_EMAIL = "anna@example.com"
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

    def get_list(self, limit: int, offset: int) -> EntityListPage[Organization]:
        raise AssertionError

    def set_active(self, organization_id: int, is_active: bool) -> Organization | None:
        raise AssertionError


class FakeMemberRepository:
    def __init__(self, members: dict[int, int]) -> None:
        self.members = members

    def exists(self, organization_id: int, user_id: int) -> bool:
        return user_id in self.members

    def get_by_id(self, member_id: int) -> OrganizationMember | None:
        raise AssertionError

    def get_member_by_user_id(self, organization_id: int, user_id: int) -> OrganizationMember | None:
        member_id = self.members.get(user_id)
        if member_id is None:
            return None
        return OrganizationMember(member_id, user_id, organization_id, MemberStatus.ACTIVE)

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
        return OrganizationMember(
            INVITED_MEMBER_ID, member_entity.user_id, member_entity.organization_id, member_entity.status
        )


class FakeUserRepository:
    def get_id_by_email(self, email: str) -> int | None:
        return INVITED_USER_ID if email == INVITED_EMAIL else None

    def get_by_id(self, user_id: int) -> User | None:
        raise AssertionError

    def get_list(self, limit: int, offset: int) -> EntityListPage[User]:
        raise AssertionError

    def set_active(self, user_id: int, is_active: bool) -> User | None:
        raise AssertionError


class FakeActivityLogRepository:
    def __init__(self) -> None:
        self.entries: list[ActivityLog] = []

    def create_log_entry(self, entry: ActivityLog) -> ActivityLog:
        saved = ActivityLog(
            100, entry.organization_id, entry.actor_id, entry.entity_type, entry.entity_id, entry.action
        )
        self.entries.append(saved)
        return saved

    def get_list(self, query: GetActivityListQuery) -> EntityListPage[ActivityLog]:
        return EntityListPage[ActivityLog](items=tuple(self.entries), total=len(self.entries))

    def delete_older_than(self, organization_id: int, cutoff: datetime) -> int:
        return 0


@dataclass(frozen=True)
class CreatedNotification:
    entry: ActivityLog
    recipient_id: int
    params: Mapping[str, str]


class FakeCreateNotification:
    def __init__(self) -> None:
        self.calls: list[CreatedNotification] = []

    def execute(
        self, entry: ActivityLog, recipient_id: int, params: Mapping[str, str]
    ) -> Notification | None:
        self.calls.append(CreatedNotification(entry, recipient_id, params))
        return None


class FakeAccessRepository:
    def get_organization_access(self, user_id: int, organization_id: int) -> OrganizationAccess:
        return OrganizationAccess(
            is_active_member=True,
            permissions=frozenset({PermissionEnum.ADD_ORGANIZATION_MEMBER}),
            is_organization_active=True,
        )


def invite(
    actor: Actor, members: dict[int, int], account_email: str = INVITED_EMAIL
) -> tuple[OrganizationMember, FakeActivityLogRepository, FakeCreateNotification]:
    log = FakeActivityLogRepository()
    notifications = FakeCreateNotification()
    use_case = AddOrganizationMemberUseCase(
        organization_repository=FakeOrganizationRepository(),
        member_repository=FakeMemberRepository(members),
        user_repository=FakeUserRepository(),
        activity_log_repository=log,
        create_notification=notifications,
        authorizer=Authorizer(FakeAccessRepository()),
    )
    member = use_case.execute(actor, AddOrganizationMemberCommand(ORGANIZATION_ID, account_email))
    return member, log, notifications


def test_inviting_finds_the_person_by_their_account_email() -> None:
    member, _, _ = invite(Actor(INVITER_USER_ID, is_superuser=False), {INVITER_USER_ID: INVITER_MEMBER_ID})

    assert (member.user_id, member.status) == (INVITED_USER_ID, MemberStatus.INVITED)


def test_an_email_without_an_account_cannot_be_invited() -> None:
    with pytest.raises(UserNotFoundError):
        invite(Actor(INVITER_USER_ID, is_superuser=False), {}, "nobody@example.com")


def test_a_member_cannot_be_invited_again() -> None:
    with pytest.raises(MemberAlreadyExistsError) as error:
        invite(Actor(INVITER_USER_ID, is_superuser=False), {INVITED_USER_ID: INVITED_MEMBER_ID})

    assert error.value.params == {"organization_id": ORGANIZATION_ID, "account_email": INVITED_EMAIL}


def test_inviting_logs_the_invitation_by_the_inviting_member() -> None:
    member, log, _ = invite(Actor(INVITER_USER_ID, is_superuser=False), {INVITER_USER_ID: INVITER_MEMBER_ID})

    [entry] = log.entries
    assert (entry.organization_id, entry.actor_id) == (ORGANIZATION_ID, INVITER_MEMBER_ID)
    assert (entry.entity_type, entry.entity_id, entry.action) == (
        EntityType.ORGANIZATION_MEMBER,
        member.id,
        ActivityAction.INVITED,
    )


def test_only_the_invited_member_is_notified_with_the_organization_name() -> None:
    _, _, notifications = invite(
        Actor(INVITER_USER_ID, is_superuser=False), {INVITER_USER_ID: INVITER_MEMBER_ID}
    )

    [call] = notifications.calls
    assert (call.recipient_id, call.entry.id, call.params) == (
        INVITED_MEMBER_ID,
        100,
        {"organization_name": "Acme"},
    )


def test_a_superuser_outside_the_organization_invites_without_an_actor() -> None:
    _, log, notifications = invite(Actor(1, is_superuser=True), {})

    assert log.entries[0].actor_id is None
    assert [call.recipient_id for call in notifications.calls] == [INVITED_MEMBER_ID]
