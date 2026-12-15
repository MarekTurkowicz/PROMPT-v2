import pytest
from pytest_django import DjangoAssertNumQueries

from app.access.adapter.outbound.relational_db.models.user import User
from app.activity.adapter.outbound.relational_db.models.activity_log import ActivityLog
from app.notification.adapter.outbound.relational_db.models.notification import (
    Notification as NotificationModel,
)
from app.notification.adapter.outbound.relational_db.repositories.notification_repository import (
    NotificationRepository,
)
from app.notification.core.domain.entities.notification import Notification
from app.notification.core.domain.enums.notification_reason_enum import NotificationReasonEnum
from app.organization.adapter.outbound.relational_db.models.organization import Organization
from app.organization.adapter.outbound.relational_db.models.organization_member import (
    OrganizationMember,
)

pytestmark = pytest.mark.django_db


@pytest.fixture
def organization() -> Organization:
    return Organization.objects.create(name="Acme")


def member(organization: Organization, email: str) -> int:
    user = User.objects.create_user(email=email, password="secret")
    return int(OrganizationMember.objects.create(organization=organization, user=user).pk)


def test_creates_all_notifications_in_one_query(
    organization: Organization, django_assert_num_queries: DjangoAssertNumQueries
) -> None:
    entry = ActivityLog.objects.create(
        organization=organization, entity_type="task", entity_id=1, action="assigned"
    )
    recipients = [member(organization, f"user{number}@example.com") for number in range(3)]
    notifications = [
        Notification(None, entry.pk, recipient_id, NotificationReasonEnum.ACTIVITY, {"title": "Zadanie"})
        for recipient_id in recipients
    ]

    with django_assert_num_queries(1):
        created = NotificationRepository().create_many_notifications_in_one_query(notifications)

    assert [notification.recipient_id for notification in created] == recipients
    assert all(
        notification.id is not None and notification.created_at is not None for notification in created
    )
    first_id = created[0].id
    assert first_id is not None
    stored = NotificationModel.objects.get(pk=first_id)
    assert (stored.reason, stored.content, stored.seen_at, stored.read_at) == (
        "activity",
        {"title": "Zadanie"},
        None,
        None,
    )
