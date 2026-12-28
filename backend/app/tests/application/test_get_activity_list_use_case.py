from datetime import datetime

import pytest

from app.access.core.application.authorizer import Authorizer
from app.access.core.domain.entities.organization_access import OrganizationAccess
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.access.core.domain.exceptions import AccessDeniedError
from app.activity.core.application.get_activity_list_use_case import GetActivityListUseCase
from app.activity.core.domain.entities.activity_log import ActivityLog
from app.activity.core.domain.enums.activity_action import ActivityAction
from app.activity.core.domain.enums.entity_type import EntityType
from app.activity.core.ports.api.queries.get_activity_list_query import GetActivityListQuery
from app.shared.core.domain.entity_list_page import EntityListPage
from app.shared.core.ports.api.actor import Actor

LOG = ActivityLog(1, 10, None, EntityType.PROJECT, 5, ActivityAction.CREATED)
PAGE = EntityListPage(items=(LOG,), total=1)


class FakeActivityLogRepository:
    def __init__(self) -> None:
        self.queries: list[GetActivityListQuery] = []

    def create_log_entry(self, entry: ActivityLog) -> ActivityLog:
        return entry

    def get_list(self, query: GetActivityListQuery) -> EntityListPage[ActivityLog]:
        self.queries.append(query)
        return PAGE

    def delete_older_than(self, organization_id: int, cutoff: datetime) -> int:
        return 0


class FakeAccessRepository:
    def __init__(self, permissions: frozenset[PermissionEnum]) -> None:
        self.permissions = permissions

    def get_organization_access(self, user_id: int, organization_id: int) -> OrganizationAccess:
        return OrganizationAccess(
            is_organization_active=True,
            is_active_member=True,
            permissions=self.permissions,
        )


def use_case(
    permissions: frozenset[PermissionEnum],
) -> tuple[GetActivityListUseCase, FakeActivityLogRepository]:
    repository = FakeActivityLogRepository()
    return GetActivityListUseCase(repository, Authorizer(FakeAccessRepository(permissions))), repository


def test_member_with_the_permission_gets_the_log() -> None:
    get_activity_list, repository = use_case(frozenset({PermissionEnum.GET_ACTIVITY_LIST}))
    query = GetActivityListQuery(organization_id=10, actions=frozenset({ActivityAction.CREATED}))

    assert get_activity_list.execute(Actor(user_id=1, is_superuser=False), query) == PAGE
    assert repository.queries == [query]


def test_member_without_the_permission_is_denied() -> None:
    get_activity_list, repository = use_case(frozenset())

    with pytest.raises(AccessDeniedError):
        get_activity_list.execute(
            Actor(user_id=1, is_superuser=False), GetActivityListQuery(organization_id=10)
        )
    assert repository.queries == []


def test_superuser_gets_the_log_without_a_role() -> None:
    get_activity_list, _ = use_case(frozenset())

    assert (
        get_activity_list.execute(
            Actor(user_id=1, is_superuser=True), GetActivityListQuery(organization_id=10)
        )
        == PAGE
    )
