import pytest
from django.db.models import CheckConstraint, Q

from app.activity.adapter.outbound.relational_db.models.activity_log import ActivityLog
from app.finance.adapter.outbound.relational_db.models.expense import Expense
from app.finance.adapter.outbound.relational_db.models.funding import Funding
from app.object_relational_schema import SCHEMA_OBJECTS
from app.organization.adapter.outbound.relational_db.models.organization_member import OrganizationMember
from app.project.adapter.outbound.relational_db.models.milestone import Milestone
from app.project.adapter.outbound.relational_db.models.project import Project
from app.shared.adapter.outbound.object_relational_db.objects import (
    EnumType,
    Table,
    missing_dependencies,
)
from app.task.adapter.outbound.relational_db.models.task_status import TaskStatus

ENUMS = {obj.name: obj for obj in SCHEMA_OBJECTS if isinstance(obj, EnumType)}

# PostgreSQL ENUM -> (model, field, check constraint). Order of values is part of the type.
RELATIONAL_FIELDS = {
    "member_status_t": (OrganizationMember, "status", "organization_member_status_valid"),
    "project_status_t": (Project, "status", "project_status_valid"),
    "status_category_t": (TaskStatus, "category", "task_status_category_valid"),
    "milestone_status_t": (Milestone, "status", "milestone_status_valid"),
    "funding_type_t": (Funding, "type", "funding_type_valid"),
    "expense_type_t": (Expense, "type", "expense_type_valid"),
    "entity_type_t": (ActivityLog, "entity_type", "activity_log_entity_type_valid"),
    "activity_action_t": (ActivityLog, "action", "activity_log_action_valid"),
}


def choice_values(model: type, field_name: str) -> tuple[str, ...]:
    field = model._meta.get_field(field_name)
    return tuple(value for value, _label in field.choices)


def constraint_values(model: type, name: str) -> tuple[str, ...]:
    constraint = next(item for item in model._meta.constraints if item.name == name)
    assert isinstance(constraint, CheckConstraint)
    condition = constraint.condition
    assert isinstance(condition, Q)
    [(lookup, values)] = condition.children
    assert lookup.endswith("__in")
    return tuple(values)


def test_every_enum_is_checked() -> None:
    assert set(ENUMS) == set(RELATIONAL_FIELDS)


@pytest.mark.parametrize("enum_name", sorted(RELATIONAL_FIELDS))
def test_enum_values_match_relational_choices(enum_name: str) -> None:
    # Same order too: PostgreSQL compares ENUM values by their position.
    model, field_name, constraint_name = RELATIONAL_FIELDS[enum_name]
    values = ENUMS[enum_name].values
    assert choice_values(model, field_name) == values
    assert constraint_values(model, constraint_name) == values


def test_schema_has_no_missing_dependencies() -> None:
    assert missing_dependencies(SCHEMA_OBJECTS) == []


def test_schema_has_twenty_tables() -> None:
    assert len([obj for obj in SCHEMA_OBJECTS if isinstance(obj, Table)]) == 20


def test_object_names_are_unique() -> None:
    names = [obj.name for obj in SCHEMA_OBJECTS]
    assert len(names) == len(set(names))
