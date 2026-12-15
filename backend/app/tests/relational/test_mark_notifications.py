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

    def post(self, path: str) -> int:
        url = f"/api/notification/organizations/{self.organization.pk}/notifications/{path}"
        return int(self.client.post(url).status_code)

    def states(self) -> dict[str, tuple[bool, bool]]:
        result = {}
        for name in ("first", "second", "foreign"):
            notification = Notification.objects.get(pk=getattr(self, name).pk)
            result[name] = (notification.seen_at is not None, notification.read_at is not None)
        return result


@pytest.fixture
def inbox() -> Inbox:
    return Inbox()


def test_opening_the_list_marks_all_member_notifications_as_seen(inbox: Inbox) -> None:
    assert inbox.post("seen-all/") == 204
    assert inbox.states() == {"first": (True, False), "second": (True, False), "foreign": (False, False)}


def test_seen_time_is_kept_when_marked_again(inbox: Inbox) -> None:
    earlier = timezone.now() - timedelta(days=1)
    Notification.objects.filter(pk=inbox.first.pk).update(seen_at=earlier)

    inbox.post("seen-all/")

    assert Notification.objects.get(pk=inbox.first.pk).seen_at == earlier


def test_undoing_seen_brings_back_only_unread_notifications(inbox: Inbox) -> None:
    now = timezone.now()
    Notification.objects.filter(pk__in=[inbox.first.pk, inbox.foreign.pk]).update(seen_at=now)
    Notification.objects.filter(pk=inbox.second.pk).update(seen_at=now, read_at=now)

    assert inbox.post("unseen-all/") == 204
    assert inbox.states() == {"first": (False, False), "second": (True, True), "foreign": (True, False)}


def test_reading_one_notification_marks_it_read_and_seen(inbox: Inbox) -> None:
    assert inbox.post(f"{inbox.first.pk}/read/") == 204
    assert inbox.states() == {"first": (True, True), "second": (False, False), "foreign": (False, False)}


def test_reading_again_keeps_the_first_read_time(inbox: Inbox) -> None:
    earlier = timezone.now() - timedelta(days=1)
    Notification.objects.filter(pk=inbox.first.pk).update(seen_at=earlier, read_at=earlier)

    inbox.post(f"{inbox.first.pk}/read/")

    stored = Notification.objects.get(pk=inbox.first.pk)
    assert (stored.seen_at, stored.read_at) == (earlier, earlier)


def test_reading_another_member_notification_gives_not_found(inbox: Inbox) -> None:
    assert inbox.post(f"{inbox.foreign.pk}/read/") == 404
    assert inbox.states()["foreign"] == (False, False)


def test_unreading_one_notification_keeps_it_seen(inbox: Inbox) -> None:
    now = timezone.now()
    Notification.objects.filter(pk=inbox.first.pk).update(seen_at=now, read_at=now)

    assert inbox.post(f"{inbox.first.pk}/unread/") == 204
    assert inbox.states()["first"] == (True, False)


def test_unreading_another_member_notification_gives_not_found(inbox: Inbox) -> None:
    now = timezone.now()
    Notification.objects.filter(pk=inbox.foreign.pk).update(seen_at=now, read_at=now)

    assert inbox.post(f"{inbox.foreign.pk}/unread/") == 404
    assert inbox.states()["foreign"] == (True, True)


def test_reading_all_marks_the_member_notifications_read_and_seen(inbox: Inbox) -> None:
    earlier = timezone.now() - timedelta(days=1)
    Notification.objects.filter(pk=inbox.first.pk).update(seen_at=earlier)

    assert inbox.post("read-all/") == 204
    assert inbox.states() == {"first": (True, True), "second": (True, True), "foreign": (False, False)}
    assert Notification.objects.get(pk=inbox.first.pk).seen_at == earlier
