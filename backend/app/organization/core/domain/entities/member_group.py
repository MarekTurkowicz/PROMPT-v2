from dataclasses import dataclass
from datetime import datetime

from app.organization.core.domain.constants import GROUP_NAME_MAX_LENGTH
from app.organization.core.domain.exceptions import InvalidGroupNameError


@dataclass(frozen=True, slots=True)
class MemberGroup:
    id: int | None
    organization_id: int
    name: str
    parent_id: int | None = None
    description: str | None = None
    created_at: datetime | None = None

    def __post_init__(self) -> None:
        name = self.name.strip()
        if not name or len(name) > GROUP_NAME_MAX_LENGTH:
            raise InvalidGroupNameError(
                self.name, f"must be between 1 and {GROUP_NAME_MAX_LENGTH} characters."
            )
        object.__setattr__(self, "name", name)
