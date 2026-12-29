from collections.abc import Callable
from typing import Any, TypeVar

NO_PERMISSION_REASON_ATTRIBUTE = "__no_permission_reason__"

ExecuteT = TypeVar("ExecuteT", bound=Callable[..., Any])


def without_permission(reason: str) -> Callable[[ExecuteT], ExecuteT]:
    def decorator(execute: ExecuteT) -> ExecuteT:
        setattr(execute, NO_PERMISSION_REASON_ATTRIBUTE, reason)
        return execute

    return decorator


def get_no_permission_reason(execute: object) -> str | None:
    reason = getattr(execute, NO_PERMISSION_REASON_ATTRIBUTE, None)
    return reason if isinstance(reason, str) else None
