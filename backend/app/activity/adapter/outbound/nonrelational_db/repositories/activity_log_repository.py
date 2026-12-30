from datetime import UTC, datetime
from typing import Any

from bson.codec_options import CodecOptions
from pymongo import ReturnDocument
from pymongo.database import Database

from app.activity.adapter.outbound.nonrelational_db.mappers.activity_log_mapper import (
    ActivityLogMapper,
)
from app.activity.core.domain.entities.activity_log import ActivityLog
from app.activity.core.ports.api.queries.get_activity_list_query import GetActivityListQuery
from app.activity.core.ports.spi.db.repositories.activity_log_port import ActivityLogPort
from app.adapter.spi.nonrelational.models.activity_logs import ACTIVITY_LOGS
from app.adapter.spi.nonrelational.models.counters import COUNTERS
from app.shared.adapter.outbound.nonrelational_db.database import get_database
from app.shared.core.domain.entity_list_page import EntityListPage


class ActivityLogRepository(ActivityLogPort):
    def __init__(self, database: Database[dict[str, Any]] | None = None) -> None:
        database = get_database() if database is None else database
        self._logs = database.get_collection(
            ACTIVITY_LOGS.name, codec_options=CodecOptions(tz_aware=True, tzinfo=UTC)
        )
        self._counters = database[COUNTERS.name]

    def create_log_entry(self, entry: ActivityLog) -> ActivityLog:
        document = ActivityLogMapper.to_model(entry)
        document["_id"] = self._next_id()
        now = datetime.now(UTC)
        # BSON dates keep milliseconds, so the returned entry must not be more precise than the stored one.
        document["created_at"] = now.replace(microsecond=now.microsecond // 1000 * 1000)
        self._logs.insert_one(document)
        return ActivityLogMapper.to_entity(document)

    def get_list(self, query: GetActivityListQuery) -> EntityListPage[ActivityLog]:
        criteria: dict[str, Any] = {"organization_id": query.organization_id}
        if query.actor_id is not None:
            criteria["actor_id"] = query.actor_id
        if query.entity_types:
            criteria["entity_type"] = {"$in": [entity_type.value for entity_type in query.entity_types]}
        if query.actions:
            criteria["action"] = {"$in": [action.value for action in query.actions]}
        if query.entity_id is not None:
            criteria["entity_id"] = query.entity_id
        created_at = {
            operator: moment
            for operator, moment in (("$gte", query.created_from), ("$lt", query.created_to))
            if moment is not None
        }
        if created_at:
            criteria["created_at"] = created_at

        page = (
            self._logs.find(criteria)
            .sort([("created_at", -1), ("_id", -1)])
            .skip(query.offset)
            .limit(query.limit)
        )
        return EntityListPage(
            items=tuple(ActivityLogMapper.to_entity(document) for document in page),
            total=self._logs.count_documents(criteria),
        )

    def delete_older_than(self, organization_id: int, cutoff: datetime) -> int:
        criteria = {"organization_id": organization_id, "created_at": {"$lt": cutoff}}
        return self._logs.delete_many(criteria).deleted_count

    def _next_id(self) -> int:
        counter = self._counters.find_one_and_update(
            {"_id": ACTIVITY_LOGS.name},
            {"$inc": {"seq": 1}},
            upsert=True,
            return_document=ReturnDocument.AFTER,
        )
        assert counter is not None  # an upsert always returns the document
        return int(counter["seq"])
