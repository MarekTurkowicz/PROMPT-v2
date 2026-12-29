from unittest.mock import Mock

import pytest

from app.access.core.application.authorizer import Authorizer
from app.access.core.domain.entities.organization_access import OrganizationAccess
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.access.core.domain.exceptions import OrganizationBlockedError, StaffRequiredError
from app.administration.core.application.set_user_active_use_case import SetUserActiveUseCase
from app.administration.core.domain.exceptions import (
    CannotBlockOwnAccountError,
    CannotChangeSuperuserError,
)
from app.administration.core.ports.api.commands.set_user_active_command import SetUserActiveCommand
from app.shared.core.ports.api.actor import Actor

STAFF = Actor(user_id=1, is_superuser=False, is_staff=True)


def set_user_active(actor: Actor, user_id: int, is_active: bool, target_is_superuser: bool = False) -> Mock:
    repository = Mock()
    repository.get_by_id.return_value.is_superuser = target_is_superuser
    SetUserActiveUseCase(repository, Authorizer(Mock())).execute(
        actor, SetUserActiveCommand(user_id, is_active)
    )
    return repository


@pytest.mark.parametrize("actor", [STAFF, Actor(user_id=1, is_superuser=True)])
def test_system_administrator_blocks_another_account(actor: Actor) -> None:
    set_user_active(actor, 2, False).set_active.assert_called_once_with(2, False)


def test_other_users_cannot_block_accounts() -> None:
    with pytest.raises(StaffRequiredError):
        set_user_active(Actor(user_id=1, is_superuser=False), 2, False)


def test_administrator_cannot_block_own_account() -> None:
    with pytest.raises(CannotBlockOwnAccountError):
        set_user_active(STAFF, STAFF.user_id, False)


@pytest.mark.parametrize("is_active", [False, True])
def test_staff_cannot_change_a_superuser(is_active: bool) -> None:
    with pytest.raises(CannotChangeSuperuserError):
        set_user_active(STAFF, 2, is_active, target_is_superuser=True)


def test_superuser_blocks_another_superuser() -> None:
    repository = set_user_active(Actor(user_id=1, is_superuser=True), 2, False, target_is_superuser=True)

    repository.set_active.assert_called_once_with(2, False)


def test_blocked_organization_grants_no_permissions() -> None:
    repository = Mock()
    repository.get_organization_access.return_value = OrganizationAccess(
        is_active_member=True,
        permissions=frozenset(PermissionEnum),
        is_organization_active=False,
    )

    with pytest.raises(OrganizationBlockedError):
        Authorizer(repository).authorize(STAFF, PermissionEnum.GET_PROJECT_LIST, 10)
