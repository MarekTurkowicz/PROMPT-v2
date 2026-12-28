from typing import Any

from app.activity.core.domain.entities.activity_log import ActivityLog
from app.activity.core.domain.enums.activity_action import ActivityAction
from app.activity.core.domain.enums.entity_type import EntityType
from app.shared.core.ports.spi.db.base_mapper import BaseMapper


class ActivityLogMapper(BaseMapper[dict[str, Any], ActivityLog]):
    @staticmethod
    def to_entity(model: dict[str, Any]) -> ActivityLog:
        return ActivityLog(
            id=model["_id"],
            organization_id=model["organization_id"],
            actor_id=model.get("actor_id"),
            entity_type=EntityType(model["entity_type"]),
            entity_id=model["entity_id"],
            action=ActivityAction(model["action"]),
            changes={field: (old, new) for field, (old, new) in model["changes"].items()},
            created_at=model["created_at"],
        )

    @staticmethod
    def to_model(entity: ActivityLog) -> dict[str, Any]:
        model: dict[str, Any] = {
            "organization_id": entity.organization_id,
            "actor_id": entity.actor_id,
            "entity_type": entity.entity_type.value,
            "entity_id": entity.entity_id,
            "action": entity.action.value,
            "changes": {field: [old, new] for field, (old, new) in entity.changes.items()},
            "created_at": entity.created_at,
        }
        if entity.id is not None:
            model["_id"] = entity.id
        return model
