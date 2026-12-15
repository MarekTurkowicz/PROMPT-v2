import pytest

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
