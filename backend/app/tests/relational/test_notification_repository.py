import pytest
from django.utils import timezone

from app.access.adapter.outbound.relational_db.models.user import User
from app.activity.adapter.outbound.relational_db.models.activity_log import ActivityLog
from app.notification.adapter.outbound.relational_db.models.notification import (
    Notification as NotificationModel,
)
from app.notification.adapter.outbound.relational_db.repositories.notification_repository import (
    NotificationRepository,
)
from app.notification.core.domain.entities.notification import Notification
from app.organization.adapter.outbound.relational_db.models.organization import Organization
from app.organization.adapter.outbound.relational_db.models.organization_member import (
    OrganizationMember,
)

pytestmark = pytest.mark.django_db


def test_creates_a_notification_for_the_member() -> None:
    organization = Organization.objects.create(name="Acme")
    user = User.objects.create_user(email="anna@example.com", password="secret")
    recipient = OrganizationMember.objects.create(organization=organization, user=user)
    entry = ActivityLog.objects.create(
        organization=organization, entity_type="task", entity_id=1, action="assigned"
    )

    created = NotificationRepository().create_notification(
        Notification(None, entry.pk, recipient.pk, {"title": "Zadanie"})
    )

    assert created.id is not None
    stored = NotificationModel.objects.get(pk=created.id)
    assert (stored.activity_log_entry_id, stored.recipient_id, stored.content) == (
        entry.pk,
        recipient.pk,
        {"title": "Zadanie"},
    )
    assert (stored.seen_at, stored.read_at) == (None, None)


def test_lists_only_the_member_notifications_newest_first_with_their_log_entries() -> None:
    organization = Organization.objects.create(name="Acme")
    anna = OrganizationMember.objects.create(
        organization=organization, user=User.objects.create_user(email="anna@example.com", password="secret")
    )
    jan = OrganizationMember.objects.create(
        organization=organization, user=User.objects.create_user(email="jan@example.com", password="secret")
    )
    entries = [
        ActivityLog.objects.create(
            organization=organization, entity_type="task", entity_id=task, action="assigned"
        )
        for task in (1, 2, 3)
    ]
    for entry in entries:
        NotificationModel.objects.create(activity_log_entry=entry, recipient=anna, content={"task": "x"})
    NotificationModel.objects.create(activity_log_entry=entries[0], recipient=jan)

    page = NotificationRepository().get_notifications_list(anna.pk, limit=2, offset=0)

    assert page.total == 3
    assert [item.activity_log_entry.entity_id for item in page.items] == [3, 2]
    assert all(item.notification.recipient_id == anna.pk for item in page.items)
    next_page = NotificationRepository().get_notifications_list(anna.pk, limit=2, offset=2)
    assert [item.activity_log_entry.entity_id for item in next_page.items] == [1]


def test_counts_the_member_unseen_notifications() -> None:
    organization = Organization.objects.create(name="Acme")
    anna = OrganizationMember.objects.create(
        organization=organization, user=User.objects.create_user(email="anna@example.com", password="secret")
    )
    jan = OrganizationMember.objects.create(
        organization=organization, user=User.objects.create_user(email="jan@example.com", password="secret")
    )
    entries = [
        ActivityLog.objects.create(
            organization=organization, entity_type="task", entity_id=task, action="assigned"
        )
        for task in (1, 2, 3)
    ]
    NotificationModel.objects.create(activity_log_entry=entries[0], recipient=anna)
    NotificationModel.objects.create(activity_log_entry=entries[1], recipient=anna)
    NotificationModel.objects.create(activity_log_entry=entries[2], recipient=anna, seen_at=timezone.now())
    NotificationModel.objects.create(activity_log_entry=entries[0], recipient=jan)

    assert NotificationRepository().get_unseen_notifications_count(anna.pk) == 2
