import pytest
from rest_framework.test import APIClient

from app.access.adapter.outbound.relational_db.models.user import User
from app.activity.adapter.outbound.relational_db.models.activity_log import ActivityLog
from app.notification.adapter.outbound.relational_db.models.notification import Notification
from app.organization.adapter.outbound.relational_db.models.organization import Organization
from app.organization.adapter.outbound.relational_db.models.organization_member import (
    OrganizationMember,
)

pytestmark = pytest.mark.django_db


def test_the_member_sees_their_notifications_with_the_log_data() -> None:
    organization = Organization.objects.create(name="Acme")
    user = User.objects.create_user(email="anna@example.com", password="secret")
    member = OrganizationMember.objects.create(organization=organization, user=user)
    entry = ActivityLog.objects.create(
        organization=organization, entity_type="member_group", entity_id=9, action="added_to_group"
    )
    notification = Notification.objects.create(
        activity_log_entry=entry, recipient=member, content={"group_name": "Backend"}
    )
    client = APIClient()
    client.force_login(user)

    response = client.get(f"/api/notification/organizations/{organization.pk}/notifications/")

    assert response.status_code == 200
    body = response.json()
    assert (body["total"], body["limit"], body["offset"]) == (1, 50, 0)
    [item] = body["items"]
    assert item["id"] == notification.pk
    assert item["template"] == "member_group.added_to_group"
    assert (item["entity_type"], item["entity_id"], item["action"]) == ("member_group", 9, "added_to_group")
    assert item["params"] == {"group_name": "Backend"}
    assert (item["seen_at"], item["read_at"]) == (None, None)


def test_a_user_outside_the_organization_gets_forbidden() -> None:
    organization = Organization.objects.create(name="Acme")
    client = APIClient()
    client.force_login(User.objects.create_user(email="obcy@example.com", password="secret"))

    response = client.get(f"/api/notification/organizations/{organization.pk}/notifications/")

    assert response.status_code == 403


def test_an_anonymous_user_is_not_let_in() -> None:
    organization = Organization.objects.create(name="Acme")

    response = APIClient().get(f"/api/notification/organizations/{organization.pk}/notifications/")

    assert response.status_code in (401, 403)


def test_the_member_sees_how_many_notifications_are_unseen() -> None:
    organization = Organization.objects.create(name="Acme")
    user = User.objects.create_user(email="anna@example.com", password="secret")
    member = OrganizationMember.objects.create(organization=organization, user=user)
    entry = ActivityLog.objects.create(
        organization=organization, entity_type="task", entity_id=1, action="assigned"
    )
    Notification.objects.create(activity_log_entry=entry, recipient=member)
    client = APIClient()
    client.force_login(user)

    response = client.get(f"/api/notification/organizations/{organization.pk}/notifications/unseen-count/")

    assert (response.status_code, response.json()) == (200, {"count": 1})
