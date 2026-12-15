from datetime import UTC, datetime

import pytest

from app.notification.core.domain.entities.notification import Notification
from app.notification.core.domain.enums.notification_reason_enum import NotificationReasonEnum

NOW = datetime(2026, 12, 15, 10, tzinfo=UTC)


def notification(**fields: object) -> Notification:
    return Notification(
        id=None,
        activity_log_entry_id=1,
        recipient_id=5,
        reason=NotificationReasonEnum.ACTIVITY,
        **fields,  # type: ignore[arg-type]
    )


def test_new_notification_is_neither_seen_nor_read() -> None:
    created = notification()

    assert not created.is_seen
    assert not created.is_read


def test_seen_and_read_follow_their_dates() -> None:
    handled = notification(seen_at=NOW, read_at=NOW)

    assert handled.is_seen
    assert handled.is_read


def test_content_cannot_be_changed_after_creation() -> None:
    source = {"title": "Zaproszenie"}
    created = notification(content=source)
    source["title"] = "Zmienione"

    assert created.content == {"title": "Zaproszenie"}
    with pytest.raises(TypeError):
        created.content["title"] = "Zmienione"  # type: ignore[index]


@pytest.mark.parametrize(
    ("now", "cutoff"),
    [
        (NOW, datetime(2026, 6, 18, 10, tzinfo=UTC)),
        (datetime(2028, 3, 1, 10, tzinfo=UTC), datetime(2027, 9, 3, 10, tzinfo=UTC)),
    ],
)
def test_notifications_older_than_180_days_are_deletable(now: datetime, cutoff: datetime) -> None:
    assert Notification.deletable_before(now) == cutoff
