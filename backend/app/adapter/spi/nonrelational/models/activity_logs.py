from pymongo import IndexModel

from app.activity.core.domain.enums.activity_action import ActivityAction
from app.activity.core.domain.enums.entity_type import EntityType
from app.adapter.spi.nonrelational.models._schema import (
    DATE,
    LONG,
    OPT_LONG,
    PRESENT_ID,
    CollectionSpec,
    bson,
    document,
    enum,
)
from app.shared.adapter.outbound.relational_db.enums import enum_values

ACTIVITY_LOGS = CollectionSpec(
    name="activity_logs",
    schema=document(
        {
            "organization_id": LONG,
            "project_id": OPT_LONG,
            "actor_id": OPT_LONG,
            "entity_type": enum(enum_values(EntityType)),
            "entity_id": LONG,
            "action": enum(enum_values(ActivityAction)),
            "changes": bson("object"),
            "created_at": DATE,
        }
    ),
    indexes=[
        IndexModel([("organization_id", 1), ("entity_type", 1), ("entity_id", 1), ("created_at", -1)]),
        IndexModel([("organization_id", 1), ("created_at", -1)]),
        IndexModel(
            [("organization_id", 1), ("project_id", 1), ("created_at", -1)],
            partialFilterExpression={"project_id": PRESENT_ID},
        ),
    ],
)
