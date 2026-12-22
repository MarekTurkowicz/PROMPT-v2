import pytest

from app.access.core.application.authorizer import Authorizer
from app.access.core.domain.entities.organization_access import OrganizationAccess
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.access.core.domain.exceptions import (
    OrganizationAccessNotFoundError,
    PermissionEscalationError,
)
from app.shared.core.ports.api.actor import Actor

HELD = frozenset({PermissionEnum.GET_GROUP_LIST, PermissionEnum.UPDATE_GROUP})


class AccessRepositoryFake:
    def __init__(self, access: OrganizationAccess | None) -> None:
        self.access = access

    def get_organization_access(self, user_id: int, organization_id: int) -> OrganizationAccess | None:
        return self.access


def _authorizer(access: OrganizationAccess | None) -> Authorizer:
    return Authorizer(AccessRepositoryFake(access))


def test_grant_of_held_permissions_passes() -> None:
    authorizer = _authorizer(OrganizationAccess(is_active_member=True, permissions=HELD))
    authorizer.authorize_grant(
        Actor(user_id=1, is_superuser=False), 4, frozenset({PermissionEnum.UPDATE_GROUP})
    )


def test_grant_of_a_missing_permission_is_forbidden() -> None:
    authorizer = _authorizer(OrganizationAccess(is_active_member=True, permissions=HELD))
    with pytest.raises(PermissionEscalationError) as error:
        authorizer.authorize_grant(
            Actor(user_id=1, is_superuser=False), 4, HELD | {PermissionEnum.DELETE_GROUP}
        )
    assert error.value.params["missing"] == ["organization.delete_group"]


def test_superuser_and_empty_grants_skip_the_check() -> None:
    authorizer = _authorizer(None)
    authorizer.authorize_grant(Actor(user_id=1, is_superuser=True), 4, HELD)
    authorizer.authorize_grant(Actor(user_id=1, is_superuser=False), 4, frozenset())


def test_grant_outside_the_organization_is_not_found() -> None:
    with pytest.raises(OrganizationAccessNotFoundError):
        _authorizer(None).authorize_grant(Actor(user_id=1, is_superuser=False), 4, HELD)
