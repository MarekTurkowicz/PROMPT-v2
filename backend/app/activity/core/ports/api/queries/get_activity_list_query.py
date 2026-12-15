from dataclasses import dataclass
from datetime import datetime

from app.activity.core.domain.enums.activity_action import ActivityAction
from app.activity.core.domain.enums.entity_type import EntityType
from app.shared.core.domain.constants import PAGE_OFFSET_MIN, PAGE_SIZE_DEFAULT


@dataclass(frozen=True, slots=True)
class GetActivityListQuery:
    organization_id: int
    actor_id: int | None = None
    entity_types: frozenset[EntityType] = frozenset()
    actions: frozenset[ActivityAction] = frozenset()
    entity_id: int | None = None
    created_from: datetime | None = None
    created_to: datetime | None = None
    limit: int = PAGE_SIZE_DEFAULT
    offset: int = PAGE_OFFSET_MIN
