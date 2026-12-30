import os
import uuid
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
from pymongo import MongoClient
from pymongo.database import Database

from app.activity.adapter.outbound.nonrelational_db.repositories.activity_log_repository import (
    ActivityLogRepository,
)
from app.activity.core.domain.entities.activity_log import ActivityLog
from app.activity.core.domain.enums.activity_action import ActivityAction
from app.activity.core.domain.enums.entity_type import EntityType
from app.activity.core.ports.api.queries.get_activity_list_query import GetActivityListQuery
from app.adapter.spi.nonrelational.init_mongo import init_mongo
from app.shared.adapter.outbound.nonrelational_db.database import DEFAULT_MONGO_URL

ORGANIZATION_ID = 1


@pytest.fixture
def db() -> Iterator[Database[dict[str, Any]]]:
    client: MongoClient[dict[str, Any]] = MongoClient(
        os.environ.get("MONGO_URL", DEFAULT_MONGO_URL), serverSelectionTimeoutMS=3000
    )
    name = f"promt_test_{uuid.uuid4().hex[:8]}"
    try:
        init_mongo(client[name])
        yield client[name]
    finally:
        client.drop_database(name)
        client.close()


@pytest.fixture
def repository(db: Database[dict[str, Any]]) -> ActivityLogRepository:
    return ActivityLogRepository(db)


def entry(
    organization_id: int = ORGANIZATION_ID,
    entity_type: EntityType = EntityType.PROJECT,
    action: ActivityAction = ActivityAction.CREATED,
    entity_id: int = 1,
    changes: dict[str, tuple[object, object]] | None = None,
    actor_id: int | None = None,
) -> ActivityLog:
    return ActivityLog(
        id=None,
        organization_id=organization_id,
        actor_id=actor_id,
        entity_type=entity_type,
        entity_id=entity_id,
        action=action,
        changes=changes or {},
    )


def test_append_returns_the_saved_entry(
    repository: ActivityLogRepository, db: Database[dict[str, Any]]
) -> None:
    saved = repository.create_log_entry(entry(changes={"name": ("Old", "New")}))

    assert saved.id is not None
    assert saved.created_at is not None
    stored = db.activity_logs.find_one({"_id": saved.id})
    assert stored is not None
    assert stored["changes"] == {"name": ["Old", "New"]}
    assert repository.get_list(GetActivityListQuery(ORGANIZATION_ID)).items == (saved,)


def test_list_returns_the_changes_as_pairs(repository: ActivityLogRepository) -> None:
    repository.create_log_entry(entry(action=ActivityAction.UPDATED, changes={"name": ("Old", "New")}))

    [listed] = repository.get_list(GetActivityListQuery(ORGANIZATION_ID)).items

    assert listed.changes == {"name": ("Old", "New")}


def test_list_is_newest_first(repository: ActivityLogRepository) -> None:
    first = repository.create_log_entry(entry(entity_id=1))
    second = repository.create_log_entry(entry(entity_id=2))

    assert [log.id for log in repository.get_list(GetActivityListQuery(ORGANIZATION_ID)).items] == [
        second.id,
        first.id,
    ]


def test_list_filters_by_entity_types_and_actions(repository: ActivityLogRepository) -> None:
    repository.create_log_entry(entry(entity_type=EntityType.PROJECT, action=ActivityAction.CREATED))
    repository.create_log_entry(entry(entity_type=EntityType.PROJECT, action=ActivityAction.UPDATED))
    repository.create_log_entry(entry(entity_type=EntityType.PROJECT, action=ActivityAction.DELETED))
    repository.create_log_entry(entry(entity_type=EntityType.TASK, action=ActivityAction.CREATED))

    listed = repository.get_list(
        GetActivityListQuery(
            ORGANIZATION_ID,
            entity_types=frozenset({EntityType.PROJECT}),
            actions=frozenset({ActivityAction.CREATED, ActivityAction.DELETED}),
        )
    ).items

    assert {(log.entity_type, log.action) for log in listed} == {
        (EntityType.PROJECT, ActivityAction.CREATED),
        (EntityType.PROJECT, ActivityAction.DELETED),
    }


def test_list_filters_by_actor_entity_and_creation_time(repository: ActivityLogRepository) -> None:
    repository.create_log_entry(entry(actor_id=7, entity_id=1))
    saved = repository.create_log_entry(entry(actor_id=7, entity_id=2))
    repository.create_log_entry(entry(actor_id=8, entity_id=2))
    assert saved.created_at is not None

    def ids(query: GetActivityListQuery) -> list[int | None]:
        return [log.id for log in repository.get_list(query).items]

    assert ids(GetActivityListQuery(ORGANIZATION_ID, actor_id=7, entity_id=2)) == [saved.id]
    assert saved.id in ids(GetActivityListQuery(ORGANIZATION_ID, created_from=saved.created_at))
    assert saved.id not in ids(GetActivityListQuery(ORGANIZATION_ID, created_to=saved.created_at))


def test_list_shows_only_the_given_organization(repository: ActivityLogRepository) -> None:
    repository.create_log_entry(entry())
    repository.create_log_entry(entry(organization_id=2))

    listed = repository.get_list(GetActivityListQuery(ORGANIZATION_ID)).items

    assert [log.organization_id for log in listed] == [ORGANIZATION_ID]


def test_list_pages_with_limit_and_offset(repository: ActivityLogRepository) -> None:
    saved = [repository.create_log_entry(entry(entity_id=number)) for number in range(3)]

    page = repository.get_list(GetActivityListQuery(ORGANIZATION_ID, limit=1, offset=1))

    assert [log.id for log in page.items] == [saved[1].id]
    assert page.total == 3


def test_delete_older_than_keeps_newer_entries_and_other_organizations(
    repository: ActivityLogRepository, db: Database[dict[str, Any]]
) -> None:
    old = repository.create_log_entry(entry(entity_id=1))
    new = repository.create_log_entry(entry(entity_id=2))
    other = repository.create_log_entry(entry(organization_id=2))
    db.activity_logs.update_many(
        {"_id": {"$in": [old.id, other.id]}},
        {"$set": {"created_at": datetime.now(UTC) - timedelta(days=200)}},
    )

    deleted = repository.delete_older_than(ORGANIZATION_ID, datetime.now(UTC) - timedelta(days=183))

    assert deleted == 1
    assert [log.id for log in repository.get_list(GetActivityListQuery(ORGANIZATION_ID)).items] == [new.id]
    assert repository.get_list(GetActivityListQuery(2)).total == 1
