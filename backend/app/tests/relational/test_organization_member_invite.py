import pytest
from rest_framework.test import APIClient

from app.access.adapter.outbound.relational_db.models.user import User
from app.activity.adapter.outbound.relational_db.models.activity_log import ActivityLog
from app.notification.adapter.outbound.relational_db.models.notification import Notification
from app.organization.adapter.outbound.relational_db.models.organization import Organization

pytestmark = pytest.mark.django_db


def test_inviting_a_user_stores_the_log_entry_and_the_notification() -> None:
    organization = Organization.objects.create(name="Acme")
    invited = User.objects.create_user(email="anna@example.com", password="secret")
    client = APIClient()
    client.force_login(User.objects.create_superuser(email="admin@example.com", password="secret"))

    response = client.post(f"/api/organization/{organization.pk}/members/", {"user_id": invited.pk})

    assert response.status_code == 201
    member_id = response.json()["id"]
    entry = ActivityLog.objects.get(entity_type="organization_member", entity_id=member_id)
    assert (entry.action, entry.actor_id) == ("invited", None)
    notification = Notification.objects.get(recipient_id=member_id)
    assert (notification.activity_log_entry_id, notification.reason) == (entry.pk, "activity")
    assert notification.content["body"] == "Zaproszono cię do organizacji Acme."
