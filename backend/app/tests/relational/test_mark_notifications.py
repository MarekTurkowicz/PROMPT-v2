from datetime import timedelta

import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from app.access.adapter.outbound.relational_db.models.user import User
from app.activity.adapter.outbound.relational_db.models.activity_log import ActivityLog
from app.notification.adapter.outbound.relational_db.models.notification import Notification
from app.organization.adapter.outbound.relational_db.models.organization import Organization
from app.organization.adapter.outbound.relational_db.models.organization_member import (
    OrganizationMember,
)

pytestmark = pytest.mark.django_db


class Inbox:
    def __init__(self) -> None:
        self.organization = Organization.objects.create(name="Acme")
        self.user = User.objects.create_user(email="anna@example.com", password="secret")
        self.member = OrganizationMember.objects.create(organization=self.organization, user=self.user)
        other = OrganizationMember.objects.create(
            organization=self.organization,
            user=User.objects.create_user(email="jan@example.com", password="secret"),
        )
        entries = [
            ActivityLog.objects.create(
                organization=self.organization, entity_type="task", entity_id=task, action="assigned"
            )
            for task in (1, 2)
        ]
        self.first = Notification.objects.create(activity_log_entry=entries[0], recipient=self.member)
        self.second = Notification.objects.create(activity_log_entry=entries[1], recipient=self.member)
        self.foreign = Notification.objects.create(activity_log_entry=entries[0], recipient=other)
        self.client = APIClient()
        self.client.force_login(self.user)

    def post(self, path: str, body: dict[str, object]) -> tuple[int, object]:
        url = f"/api/notification/organizations/{self.organization.pk}/notifications/{path}"
        response = self.client.post(url, body, format="json")
        return int(response.status_code), response.json()

    def states(self) -> dict[str, bool]:
        result = {}
        for name in ("first", "second", "foreign"):
            notification = Notification.objects.get(pk=getattr(self, name).pk)
            result[name] = notification.read_at is not None
        return result


@pytest.fixture
def inbox() -> Inbox:
    return Inbox()


def test_reading_chosen_notifications_returns_the_member_ids(inbox: Inbox) -> None:
    ids = [inbox.first.pk, inbox.foreign.pk, 999]

    assert inbox.post("mark/", {"ids": ids, "action": "read"}) == (200, {"ids": [inbox.first.pk]})
    assert inbox.states() == {"first": True, "second": False, "foreign": False}


def test_reading_again_keeps_the_first_read_time(inbox: Inbox) -> None:
    earlier = timezone.now() - timedelta(days=1)
    Notification.objects.filter(pk=inbox.first.pk).update(read_at=earlier)

    inbox.post("mark/", {"ids": [inbox.first.pk], "action": "read"})

    stored = Notification.objects.get(pk=inbox.first.pk)
    assert stored.read_at == earlier


def test_chosen_notifications_can_be_marked_unread(inbox: Inbox) -> None:
    now = timezone.now()
    Notification.objects.filter(pk=inbox.first.pk).update(read_at=now)

    assert inbox.post("mark/", {"ids": [inbox.first.pk], "action": "unread"}) == (
        200,
        {"ids": [inbox.first.pk]},
    )
    assert not inbox.states()["first"]


@pytest.mark.parametrize(
    "body",
    [
        {"ids": [], "action": "read"},
        {"ids": [1], "action": "seen"},
        {"ids": [0], "action": "read"},
        {"action": "read"},
    ],
)
def test_invalid_mark_requests_are_rejected(inbox: Inbox, body: dict[str, object]) -> None:
    status, _ = inbox.post("mark/", body)
    assert status == 400


def test_reading_all_changes_only_the_member_unread_notifications(inbox: Inbox) -> None:
    earlier = timezone.now() - timedelta(days=1)
    Notification.objects.filter(pk=inbox.first.pk).update(read_at=earlier)

    assert inbox.post("mark-all-as-read/", {}) == (200, {"count": 1})
    assert inbox.states() == {"first": True, "second": True, "foreign": False}
    assert Notification.objects.get(pk=inbox.first.pk).read_at == earlier
