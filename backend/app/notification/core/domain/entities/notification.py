from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime
from types import MappingProxyType


@dataclass(frozen=True, slots=True)
class Notification:
    id: int | None
    activity_log_entry_id: int
    recipient_id: int
    content: Mapping[str, str] = field(default_factory=dict)
    seen_at: datetime | None = None
    read_at: datetime | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "content", MappingProxyType(dict(self.content)))

    @property
    def is_seen(self) -> bool:
        return self.seen_at is not None

    @property
    def is_read(self) -> bool:
        return self.read_at is not None
