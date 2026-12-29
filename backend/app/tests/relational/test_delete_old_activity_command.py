from datetime import UTC, datetime, timedelta

import pytest
from django.core.management import call_command

from app.access.adapter.outbound.relational_db.models.user import User
from app.activity.adapter.outbound.relational_db.models.activity_log import (
    ActivityLog as ActivityLogModel,
)
from app.activity.adapter.outbound.relational_db.repositories.activity_log_repository import (
    ActivityLogRepository,
)
from app.activity.core.domain.entities.activity_log import ActivityLog
from app.activity.core.domain.enums.activity_action import ActivityAction
from app.activity.core.domain.enums.entity_type import EntityType
from app.notification.adapter.outbound.relational_db.models.notification import Notification
from app.organization.adapter.outbound.relational_db.models.organization import Organization
from app.organization.adapter.outbound.relational_db.models.organization_member import (
    OrganizationMember,
)

pytestmark = pytest.mark.django_db


def add_entry(organization_id: int, age_in_days: int) -> int:
    saved = ActivityLogRepository().create_log_entry(
        ActivityLog(None, organization_id, None, EntityType.PROJECT, 1, ActivityAction.CREATED)
    )
    assert saved.id is not None
    ActivityLogModel.objects.filter(pk=saved.id).update(
        created_at=datetime.now(UTC) - timedelta(days=age_in_days)
    )
    return saved.id


def test_deletes_expired_entries_in_every_organization(capsys: pytest.CaptureFixture[str]) -> None:
    first = int(Organization.objects.create(name="First").pk)
    second = int(Organization.objects.create(name="Second").pk)
    add_entry(first, age_in_days=200)
    add_entry(second, age_in_days=200)
    kept = [add_entry(first, age_in_days=150), add_entry(second, age_in_days=1)]

    call_command("delete_old_activity")

    assert sorted(ActivityLogModel.objects.values_list("pk", flat=True)) == sorted(kept)
    assert "Deleted 2 activity log entries" in capsys.readouterr().out


def test_each_organization_keeps_its_own_number_of_months(capsys: pytest.CaptureFixture[str]) -> None:
    short = int(Organization.objects.create(name="Short", settings={"activity_retention_months": 1}).pk)
    default = int(Organization.objects.create(name="Default").pk)
    long = int(Organization.objects.create(name="Long", settings={"activity_retention_months": 12}).pk)
    expired = add_entry(short, age_in_days=45)
    add_entry(default, age_in_days=200)
    kept = [
        add_entry(short, age_in_days=20),
        add_entry(default, age_in_days=45),
        add_entry(long, age_in_days=200),
    ]
    user = User.objects.create_user(email="anna@example.com", password="secret")
    recipient = OrganizationMember.objects.create(organization_id=short, user=user)
    for entry_id in (expired, kept[0]):
        Notification.objects.create(activity_log_entry_id=entry_id, recipient=recipient)

    call_command("delete_old_activity")

    assert sorted(ActivityLogModel.objects.values_list("pk", flat=True)) == sorted(kept)
    assert list(Notification.objects.values_list("activity_log_entry_id", flat=True)) == [kept[0]]
    assert "Deleted 2 activity log entries" in capsys.readouterr().out
