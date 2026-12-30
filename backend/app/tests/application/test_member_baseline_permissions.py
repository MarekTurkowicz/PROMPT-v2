import pytest

from app.access.core.application.authorizer import Authorizer
from app.access.core.domain.constants import MEMBER_BASELINE_PERMISSIONS
from app.access.core.domain.entities.organization_access import OrganizationAccess
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.access.core.domain.exceptions import AccessDeniedError, InactiveMembershipError
from app.shared.core.ports.api.actor import Actor

ACTOR = Actor(user_id=1, is_superuser=False)


class AccessRepositoryFake:
    def __init__(self, access: OrganizationAccess) -> None:
        self.access = access

    def get_organization_access(self, user_id: int, organization_id: int) -> OrganizationAccess:
        return self.access


@pytest.mark.parametrize("permission", sorted(MEMBER_BASELINE_PERMISSIONS))
def test_an_active_member_without_roles_holds_the_baseline(permission: PermissionEnum) -> None:
    authorizer = Authorizer(
        AccessRepositoryFake(OrganizationAccess(is_active_member=True, permissions=frozenset()))
    )
    authorizer.authorize(ACTOR, permission, 4)


def test_the_baseline_does_not_cover_other_permissions() -> None:
    authorizer = Authorizer(
        AccessRepositoryFake(OrganizationAccess(is_active_member=True, permissions=frozenset()))
    )
    with pytest.raises(AccessDeniedError):
        authorizer.authorize(ACTOR, PermissionEnum.UPDATE_MEMBER_PROFILE, 4)


def test_an_inactive_member_has_no_baseline() -> None:
    authorizer = Authorizer(
        AccessRepositoryFake(OrganizationAccess(is_active_member=False, permissions=frozenset()))
    )
    with pytest.raises(InactiveMembershipError):
        authorizer.authorize(ACTOR, PermissionEnum.UPDATE_OWN_MEMBER_PROFILE, 4)
