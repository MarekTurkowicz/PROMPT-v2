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

    def states(self) -> dict[str, tuple[bool, bool]]:
        result = {}
        for name in ("first", "second", "foreign"):
            notification = Notification.objects.get(pk=getattr(self, name).pk)
            result[name] = (notification.seen_at is not None, notification.read_at is not None)
        return result


@pytest.fixture
def inbox() -> Inbox:
    return Inbox()


def test_reading_chosen_notifications_returns_the_member_ids(inbox: Inbox) -> None:
    ids = [inbox.first.pk, inbox.foreign.pk, 999]

    assert inbox.post("mark/", {"ids": ids, "action": "read"}) == (200, {"ids": [inbox.first.pk]})
    assert inbox.states() == {"first": (True, True), "second": (False, False), "foreign": (False, False)}


def test_reading_again_keeps_the_first_read_time(inbox: Inbox) -> None:
    earlier = timezone.now() - timedelta(days=1)
    Notification.objects.filter(pk=inbox.first.pk).update(seen_at=earlier, read_at=earlier)

    inbox.post("mark/", {"ids": [inbox.first.pk], "action": "read"})

    stored = Notification.objects.get(pk=inbox.first.pk)
    assert (stored.seen_at, stored.read_at) == (earlier, earlier)


def test_unreading_chosen_notifications_keeps_them_seen(inbox: Inbox) -> None:
    now = timezone.now()
    Notification.objects.filter(pk=inbox.first.pk).update(seen_at=now, read_at=now)

    assert inbox.post("mark/", {"ids": [inbox.first.pk], "action": "unread"}) == (
        200,
        {"ids": [inbox.first.pk]},
    )
    assert inbox.states()["first"] == (True, False)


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


def test_seeing_all_returns_the_changed_ids(inbox: Inbox) -> None:
    earlier = timezone.now() - timedelta(days=1)
    Notification.objects.filter(pk=inbox.first.pk).update(seen_at=earlier)

    assert inbox.post("mark-all/", {"action": "seen"}) == (200, {"ids": [inbox.second.pk]})
    assert inbox.states() == {"first": (True, False), "second": (True, False), "foreign": (False, False)}
    assert Notification.objects.get(pk=inbox.first.pk).seen_at == earlier


def test_unseeing_all_brings_back_only_unread_notifications(inbox: Inbox) -> None:
    now = timezone.now()
    Notification.objects.filter(pk__in=[inbox.first.pk, inbox.foreign.pk]).update(seen_at=now)
    Notification.objects.filter(pk=inbox.second.pk).update(seen_at=now, read_at=now)

    assert inbox.post("mark-all/", {"action": "unseen"}) == (200, {"ids": [inbox.first.pk]})
    assert inbox.states() == {"first": (False, False), "second": (True, True), "foreign": (True, False)}


def test_reading_all_marks_the_member_notifications(inbox: Inbox) -> None:
    status, body = inbox.post("mark-all/", {"action": "read"})

    assert (status, body) == (200, {"ids": sorted([inbox.first.pk, inbox.second.pk])})
    assert inbox.states() == {"first": (True, True), "second": (True, True), "foreign": (False, False)}


def test_all_notifications_cannot_be_marked_unread(inbox: Inbox) -> None:
    status, _ = inbox.post("mark-all/", {"action": "unread"})
    assert status == 400
