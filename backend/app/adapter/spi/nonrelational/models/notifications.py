from pymongo import IndexModel

from app.adapter.spi.nonrelational.models._schema import (
    DATE,
    LONG,
    OPT_DATE,
    CollectionSpec,
    document,
    enum,
    nullable,
)

NOTIFICATION_REASONS = ["activity", "mention", "reminder", "manual_reminder"]
RETENTION_SECONDS = 180 * 24 * 60 * 60

# Intended shard key (sharding is not configured): recipient_member_id. Every inbox query
# filters by it, and a unique index on a sharded collection has to start with it.
NOTIFICATIONS = CollectionSpec(
    name="notifications",
    schema=document(
        {
            "recipient_member_id": LONG,
            "activity_id": LONG,  # Historical reference; the log may expire through TTL.
            "reason": enum(NOTIFICATION_REASONS),
            "content": nullable("object"),
            "seen_at": OPT_DATE,
            "read_at": OPT_DATE,
            "created_at": DATE,
        }
    ),
    indexes=[
        IndexModel([("recipient_member_id", 1), ("activity_id", 1)], unique=True),
        IndexModel([("recipient_member_id", 1), ("seen_at", 1)]),
        IndexModel([("recipient_member_id", 1), ("read_at", 1), ("created_at", -1)]),
        IndexModel([("recipient_member_id", 1), ("created_at", -1)]),
        IndexModel([("created_at", 1)], expireAfterSeconds=RETENTION_SECONDS),
    ],
)
