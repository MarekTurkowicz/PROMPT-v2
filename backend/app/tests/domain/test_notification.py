from datetime import UTC, datetime

import pytest

from app.notification.core.domain.entities.notification import Notification

NOW = datetime(2026, 12, 15, 10, tzinfo=UTC)


def notification(**fields: object) -> Notification:
    return Notification(
        id=None,
        activity_log_entry_id=1,
        recipient_id=5,
        **fields,  # type: ignore[arg-type]
    )


def test_new_notification_is_unread() -> None:
    created = notification()

    assert not created.is_read


def test_notification_with_a_read_date_is_read() -> None:
    handled = notification(read_at=NOW)

    assert handled.is_read


def test_content_cannot_be_changed_after_creation() -> None:
    source = {"title": "Zaproszenie"}
    created = notification(content=source)
    source["title"] = "Zmienione"

    assert created.content == {"title": "Zaproszenie"}
    with pytest.raises(TypeError):
        created.content["title"] = "Zmienione"  # type: ignore[index]
