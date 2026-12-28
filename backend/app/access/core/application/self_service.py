from typing import Any

SELF_SERVICE_ATTRIBUTE = "__self_service__"


def self_service[ExecuteT: Any](execute: ExecuteT) -> ExecuteT:
    """Mark a use case that needs no permission because it only touches data of `actor.user_id`."""
    setattr(execute, SELF_SERVICE_ATTRIBUTE, True)
    return execute


def is_self_service(execute: object) -> bool:
    return getattr(execute, SELF_SERVICE_ATTRIBUTE, False) is True
