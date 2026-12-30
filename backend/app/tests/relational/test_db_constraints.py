"""The database must reject invalid rows even when domain validation is bypassed (NFR-REL-01)."""

from collections.abc import Callable
from datetime import date
from decimal import Decimal
from itertools import count
from typing import Any

import pytest
from django.apps import apps
from django.db import IntegrityError, connection, models, transaction

from app.access.adapter.outbound.relational_db.models.role import Role
from app.access.adapter.outbound.relational_db.models.role_assignment import RoleAssignment
from app.access.adapter.outbound.relational_db.models.user import User
from app.activity.adapter.outbound.relational_db.models.activity_log import ActivityLog
from app.annotation.adapter.outbound.relational_db.models.comment import Comment
from app.finance.adapter.outbound.relational_db.models.expense import Expense
from app.finance.adapter.outbound.relational_db.models.funding import Funding
from app.finance.adapter.outbound.relational_db.models.project_funding import ProjectFunding
from app.finance.adapter.outbound.relational_db.models.task_template import TaskTemplate
from app.notification.adapter.outbound.relational_db.models.notification import Notification
from app.organization.adapter.outbound.relational_db.models.member_group import MemberGroup
from app.organization.adapter.outbound.relational_db.models.organization import Organization
from app.organization.adapter.outbound.relational_db.models.organization_member import OrganizationMember
from app.project.adapter.outbound.relational_db.models.milestone import Milestone
from app.project.adapter.outbound.relational_db.models.project import Project
from app.task.adapter.outbound.relational_db.models.task import Task
from app.task.adapter.outbound.relational_db.models.task_status import TaskStatus

_sequence = count(1)

EARLIER = date(2026, 1, 1)
LATER = date(2026, 2, 1)


def insert(model: type[models.Model], **values: Any) -> None:
    """Writes the row without save(), so nothing but the database checks it."""
    model._default_manager.bulk_create([model(**values)])


def user() -> User:
    return User.objects.create(email=f"user{next(_sequence)}@example.com")


def organization() -> Organization:
    return Organization.objects.create(name="Acme")


def member(of: Organization) -> OrganizationMember:
    return OrganizationMember.objects.create(organization=of, user=user())


def project(of: Organization | None = None) -> Project:
    of = of or organization()
    return Project.objects.create(organization=of, owner=member(of), name="Project")


def funding_values(**overrides: Any) -> dict[str, Any]:
    return {"name": "Grant", "amount_total": Decimal("100")} | overrides


def funding() -> Funding:
    return Funding.objects.create(**funding_values())


def project_funding(**overrides: Any) -> ProjectFunding:
    values = {"project": project(), "funding": funding()} | overrides
    return ProjectFunding.objects.create(**values)


def status(of: Project) -> TaskStatus:
    return TaskStatus.objects.create(
        organization=of.organization, project=of, category=list(TaskStatus.Category)[0].value, name="Open"
    )


def template_values(**overrides: Any) -> dict[str, Any]:
    return {"funding": funding(), "title": "Report", "default_priority": 1} | overrides


def task_values(**overrides: Any) -> dict[str, Any]:
    of = overrides.get("project") or project()
    return {"project": of, "status": status(of), "title": "Task", "priority": 1} | overrides


def role_values() -> dict[str, Any]:
    return {"organization": organization(), "name": "Admin"}


def assignment_values() -> dict[str, Any]:
    role = Role.objects.create(**role_values())
    return {"role": role, "member": member(role.organization)}


def activity_values(**overrides: Any) -> dict[str, Any]:
    return {
        "organization": organization(),
        "entity_type": ActivityLog.EntityType.PROJECT,
        "entity_id": 1,
        "action": ActivityLog.Action.CREATED,
    } | overrides


def expense_values(**overrides: Any) -> dict[str, Any]:
    of = project()
    return {
        "project": of,
        "type": list(Expense.Type)[0].value,
        "amount": Decimal("10"),
        "spent_on_date": EARLIER,
        "created_by": of.owner,
    } | overrides


def duplicate(model: type[models.Model], values: dict[str, Any]) -> None:
    insert(model, **values)
    insert(model, **values)


def duplicate_role_assignment() -> None:
    duplicate(RoleAssignment, assignment_values())


def role_assignment_with_member_and_group() -> None:
    values = assignment_values()
    group = MemberGroup.objects.create(organization=values["role"].organization, name="Group")
    insert(RoleAssignment, **values, group=group)


def duplicate_active_project_funding() -> None:
    duplicate(ProjectFunding, {"project": project(), "funding": funding()})


def duplicate_project_funding_id_and_project() -> None:
    row = project_funding()
    # The primary key is narrower than this constraint and would always fire first, so it is
    # dropped for the rest of the (rolled back) transaction.
    with connection.cursor() as cursor:
        cursor.execute("SET CONSTRAINTS ALL IMMEDIATE")
        cursor.execute("ALTER TABLE project_funding DROP CONSTRAINT project_funding_pkey CASCADE")
    insert(ProjectFunding, id=row.pk, project=row.project, funding=funding())


def second_primary_project_funding() -> None:
    first = project_funding(is_primary=True)
    insert(ProjectFunding, project=first.project, funding=funding(), is_primary=True)


def duplicate_task_from_template() -> None:
    attached = project_funding()
    template = TaskTemplate.objects.create(**template_values(funding=attached.funding))
    duplicate(Task, task_values(project=attached.project, project_funding=attached, template=template))


def duplicate_status_name() -> None:
    values = {"organization": organization(), "category": list(TaskStatus.Category)[0].value, "name": "Open"}
    duplicate(TaskStatus, values)


def second_default_status() -> None:
    values = {
        "organization": organization(),
        "category": list(TaskStatus.Category)[0].value,
        "is_default": True,
    }
    insert(TaskStatus, **values, name="Open")
    insert(TaskStatus, **values, name="Done")


def status_values(**overrides: Any) -> dict[str, Any]:
    return {
        "organization": organization(),
        "category": list(TaskStatus.Category)[0].value,
        "name": "Open",
    } | overrides


# (constraint name, what breaks it, the breaking write)
def comment_values(**overrides: Any) -> dict[str, Any]:
    target = project()
    return {"project": target, "author": target.owner, "content": "Looks good"} | overrides


def comment_on_task_and_project() -> None:
    values = comment_values()
    target_task = Task.objects.create(**task_values(project=values["project"]))
    insert(Comment, **values | {"task": target_task})


def duplicate_notification() -> None:
    entry = ActivityLog.objects.create(**activity_values())
    duplicate(Notification, {"activity_log_entry": entry, "recipient": member(entry.organization)})


BREAKING_CASES: list[tuple[str, str, Callable[[], object]]] = [
    ("role_name_unique", "same name", lambda: duplicate(Role, role_values())),
    (
        "role_assignment_one_of_member_group",
        "neither",
        lambda: insert(RoleAssignment, **assignment_values() | {"member": None}),
    ),
    ("role_assignment_one_of_member_group", "both", role_assignment_with_member_and_group),
    ("role_assignment_unique", "same grant with nulls", duplicate_role_assignment),
    ("user_email_lowercase", "uppercase", lambda: insert(User, email="Jan@example.com")),
    (
        "activity_log_entity_type_valid",
        "unknown",
        lambda: insert(ActivityLog, **activity_values(entity_type="unknown")),
    ),
    (
        "activity_log_action_valid",
        "unknown",
        lambda: insert(ActivityLog, **activity_values(action="unknown")),
    ),
    (
        "expense_one_of_project_project_funding",
        "neither",
        lambda: insert(Expense, **expense_values(project=None, created_by=member(organization()))),
    ),
    (
        "expense_one_of_project_project_funding",
        "both",
        lambda: insert(Expense, **expense_values(project_funding=project_funding())),
    ),
    ("expense_type_valid", "unknown", lambda: insert(Expense, **expense_values(type="unknown"))),
    ("expense_amount_positive", "zero", lambda: insert(Expense, **expense_values(amount=Decimal("0")))),
    ("expense_currency_pattern", "lowercase", lambda: insert(Expense, **expense_values(currency="pln"))),
    ("funding_type_valid", "unknown", lambda: insert(Funding, **funding_values(type="unknown"))),
    ("funding_amount_positive", "zero", lambda: insert(Funding, **funding_values(amount_total=Decimal("0")))),
    ("funding_currency_code", "lowercase", lambda: insert(Funding, **funding_values(currency="pln"))),
    (
        "funding_dates_ok",
        "end before start",
        lambda: insert(Funding, **funding_values(start_date=LATER, end_date=EARLIER)),
    ),
    ("project_funding_unique", "attached twice", duplicate_active_project_funding),
    ("project_funding_id_project", "same pair", duplicate_project_funding_id_and_project),
    ("project_funding_one_primary", "two primaries", second_primary_project_funding),
    (
        "project_funding_dates_ok",
        "end before start",
        lambda: insert(
            ProjectFunding,
            project=project(),
            funding=funding(),
            allocation_start=LATER,
            allocation_end=EARLIER,
        ),
    ),
    (
        "task_template_est_hours_positive",
        "zero",
        lambda: insert(TaskTemplate, **template_values(default_est_hours=Decimal("0"))),
    ),
    (
        "task_template_due_days_not_negative",
        "negative",
        lambda: insert(TaskTemplate, **template_values(default_due_days=-1)),
    ),
    (
        "member_group_name_unique",
        "same name",
        lambda: duplicate(MemberGroup, {"organization": organization(), "name": "Group"}),
    ),
    (
        "organization_tax_id_unique",
        "same tax id",
        lambda: duplicate(Organization, {"name": "Acme", "tax_id": "123"}),
    ),
    (
        "organization_member_unique",
        "joined twice",
        lambda: duplicate(OrganizationMember, {"organization": organization(), "user": user()}),
    ),
    (
        "organization_member_status_valid",
        "unknown",
        lambda: insert(OrganizationMember, organization=organization(), user=user(), status="unknown"),
    ),
    (
        "milestone_status_valid",
        "unknown",
        lambda: insert(Milestone, project=project(), name="Stage", status="unknown"),
    ),
    (
        "project_status_valid",
        "unknown",
        lambda: Project.objects.filter(pk=project().pk).update(status="unknown"),
    ),
    (
        "project_dates_ok",
        "end before start",
        lambda: Project.objects.filter(pk=project().pk).update(start_date=LATER, end_date=EARLIER),
    ),
    (
        "task_dates_ok",
        "due before start",
        lambda: insert(Task, **task_values(start_date=LATER, due_date=EARLIER)),
    ),
    ("task_est_hours_positive", "zero", lambda: insert(Task, **task_values(est_hours=Decimal("0")))),
    ("task_template_once_per_project_funding", "created twice", duplicate_task_from_template),
    (
        "task_status_category_valid",
        "unknown",
        lambda: insert(TaskStatus, **status_values(category="unknown")),
    ),
    ("task_status_color_hex", "not hex", lambda: insert(TaskStatus, **status_values(color="red"))),
    ("task_status_name_unique", "same name without project", duplicate_status_name),
    ("task_status_one_default_in_org", "two defaults", second_default_status),
    ("comment_one_of_task_project", "both", comment_on_task_and_project),
    ("comment_one_of_task_project", "neither", lambda: insert(Comment, **comment_values(project=None))),
    ("comment_content_not_empty", "empty", lambda: insert(Comment, **comment_values(content=""))),
    ("notification_activity_recipient_unique", "notified twice", duplicate_notification),
]


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("constraint", "write"),
    [pytest.param(name, write, id=f"{name}-{what}") for name, what, write in BREAKING_CASES],
)
def test_database_rejects_the_row(constraint: str, write: Callable[[], object]) -> None:
    with pytest.raises(IntegrityError) as error, transaction.atomic():
        write()

    assert error.value.__cause__.diag.constraint_name == constraint  # type: ignore[union-attr]


def test_every_model_constraint_has_a_breaking_case() -> None:
    declared = {
        constraint.name
        for model in apps.get_app_config("app").get_models()
        for constraint in model._meta.constraints
    }

    assert {name for name, _, _ in BREAKING_CASES} == declared
