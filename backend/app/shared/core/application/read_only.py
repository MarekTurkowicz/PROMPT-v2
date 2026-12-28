from collections.abc import Callable
from typing import Any

READ_ONLY_ATTRIBUTE = "__read_only__"


def read_only[ExecuteT: Callable[..., Any]](execute: ExecuteT) -> ExecuteT:
    """Marks a use case that writes nothing, so the container runs it without a transaction."""
    setattr(execute, READ_ONLY_ATTRIBUTE, True)
    return execute


def is_read_only(execute: object) -> bool:
    return getattr(execute, READ_ONLY_ATTRIBUTE, False) is True
