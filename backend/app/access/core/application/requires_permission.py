from collections.abc import Callable
from functools import wraps
from typing import Any, Protocol, TypeVar, cast

from app.access.core.application.authorizer import Authorizer
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.shared.core.ports.api.actor import Actor
from app.shared.core.ports.api.organization_scoped_command import (
    OrganizationScopedCommand,
)

REQUIRED_PERMISSION_ATTRIBUTE = "__required_permission__"
REQUIRES_STAFF_ATTRIBUTE = "__requires_staff__"


class AuthorizedUseCase(Protocol):
    _authorizer: Authorizer


# Returning ExecuteT unchanged keeps the parameter names, so the use case still matches its inbound port.
ExecuteT = TypeVar("ExecuteT", bound=Callable[..., Any])


def requires_permission(permission: PermissionEnum) -> Callable[[ExecuteT], ExecuteT]:
    def decorator(execute: ExecuteT) -> ExecuteT:
        @wraps(execute)
        def wrapper(self: AuthorizedUseCase, actor: Actor, command: object) -> Any:
            organization_id = (
                command.organization_id if isinstance(command, OrganizationScopedCommand) else None
            )
            self._authorizer.authorize(actor, permission, organization_id)
            return execute(self, actor, command)

        setattr(wrapper, REQUIRED_PERMISSION_ATTRIBUTE, permission)
        return cast(ExecuteT, wrapper)

    return decorator


def requires_staff[ExecuteT: Callable[..., Any]](execute: ExecuteT) -> ExecuteT:
    """For use cases of the whole platform, where organization roles do not apply."""

    @wraps(execute)
    def wrapper(self: AuthorizedUseCase, actor: Actor, command: object) -> Any:
        self._authorizer.authorize_staff(actor)
        return execute(self, actor, command)

    setattr(wrapper, REQUIRES_STAFF_ATTRIBUTE, True)
    return cast(ExecuteT, wrapper)


def checks_authorization(execute: object) -> bool:
    return get_required_permission(execute) is not None or getattr(execute, REQUIRES_STAFF_ATTRIBUTE, False)


def get_required_permission(execute: object) -> PermissionEnum | None:
    permission = getattr(execute, REQUIRED_PERMISSION_ATTRIBUTE, None)
    return permission if isinstance(permission, PermissionEnum) else None
