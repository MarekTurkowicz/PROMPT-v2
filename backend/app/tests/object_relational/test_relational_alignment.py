from enum import StrEnum

import pytest

from app.activity.core.domain.enums.activity_action import ActivityAction
from app.activity.core.domain.enums.entity_type import EntityType
from app.finance.core.domain.enums.expense_type import ExpenseType
from app.finance.core.domain.enums.funding_type import FundingType
from app.notification.core.domain.enums.notification_reason_enum import NotificationReasonEnum
from app.object_relational_schema import SCHEMA_OBJECTS
from app.organization.core.domain.enums.member_status import MemberStatus
from app.project.core.domain.enums.milestone_status import MilestoneStatus
from app.project.core.domain.enums.project_status import ProjectStatus
from app.project.core.domain.enums.status_category import StatusCategory
from app.shared.adapter.outbound.object_relational_db.objects import (
    EnumType,
    Table,
    missing_dependencies,
)

ENUMS = {obj.name: obj for obj in SCHEMA_OBJECTS if isinstance(obj, EnumType)}

# PostgreSQL ENUM -> domain enum used by the relational models.
RELATIONAL_CHOICES: dict[str, type[StrEnum]] = {
    "member_status_t": MemberStatus,
    "project_status_t": ProjectStatus,
    "status_category_t": StatusCategory,
    "milestone_status_t": MilestoneStatus,
    "funding_type_t": FundingType,
    "expense_type_t": ExpenseType,
    "entity_type_t": EntityType,
    "activity_action_t": ActivityAction,
    "notification_reason_t": NotificationReasonEnum,
}


def test_every_enum_is_checked() -> None:
    assert set(ENUMS) == set(RELATIONAL_CHOICES)


@pytest.mark.parametrize("enum_name", sorted(RELATIONAL_CHOICES))
def test_enum_values_match_relational_choices(enum_name: str) -> None:
    # Same order too: PostgreSQL compares ENUM values by their position.
    choices = RELATIONAL_CHOICES[enum_name]
    assert ENUMS[enum_name].values == tuple(member.value for member in choices)


def test_schema_has_no_missing_dependencies() -> None:
    assert missing_dependencies(SCHEMA_OBJECTS) == []


def test_schema_has_twenty_tables() -> None:
    assert len([obj for obj in SCHEMA_OBJECTS if isinstance(obj, Table)]) == 20


def test_object_names_are_unique() -> None:
    names = [obj.name for obj in SCHEMA_OBJECTS]
    assert len(names) == len(set(names))
