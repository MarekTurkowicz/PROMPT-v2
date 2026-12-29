import re
from typing import Any
from urllib.parse import parse_qs, urlsplit

import pytest
from django.core import mail
from rest_framework.test import APIClient

from app.access.adapter.outbound.relational_db.models.user import User

pytestmark = pytest.mark.django_db

REQUEST_URL = "/api/access/password-reset/"
CONFIRM_URL = "/api/access/password-reset/confirm/"
EMAIL = "jan@example.com"
OLD_PASSWORD = "Old-pass-12345"
NEW_PASSWORD = "Brand-new-pass-678"


@pytest.fixture(autouse=True)
def email_settings(settings: Any) -> None:
    settings.EMAIL_ENABLED = True
    settings.FRONTEND_URL = "http://front.test"


@pytest.fixture
def user() -> User:
    return User.objects.create_user(email=EMAIL, password=OLD_PASSWORD)


def request_reset(email: str = EMAIL) -> int:
    return int(APIClient().post(REQUEST_URL, {"email": email}, format="json").status_code)


def link_params() -> dict[str, str]:
    match = re.search(r"http://\S+", str(mail.outbox[-1].body))
    assert match is not None
    link = urlsplit(match.group())
    assert (link.netloc, link.path) == ("front.test", "/reset-password")
    return {key: values[0] for key, values in parse_qs(link.query).items()}


def confirm(params: dict[str, str], new_password: str = NEW_PASSWORD) -> tuple[int, str | None]:
    response = APIClient().post(CONFIRM_URL, {**params, "new_password": new_password}, format="json")
    return response.status_code, response.data["code"] if response.data else None


def test_sends_a_link_that_changes_the_password_once(user: User) -> None:
    assert request_reset("JAN@Example.com") == 202
    assert [message.to for message in mail.outbox] == [[EMAIL]]
    params = link_params()

    assert confirm(params) == (204, None)

    user.refresh_from_db()
    assert user.check_password(NEW_PASSWORD)
    assert confirm(params, "Another-pass-999") == (400, "access.invalid_password_reset_token")


def test_answers_the_same_and_sends_nothing_for_unknown_and_inactive_accounts(user: User) -> None:
    known = APIClient().post(REQUEST_URL, {"email": EMAIL}, format="json")
    mail.outbox.clear()
    unknown = APIClient().post(REQUEST_URL, {"email": "nobody@example.com"}, format="json")
    User.objects.filter(pk=user.pk).update(is_active=False)
    inactive = APIClient().post(REQUEST_URL, {"email": EMAIL}, format="json")

    assert {(r.status_code, r.data["detail"]) for r in (known, unknown, inactive)} == {
        (202, known.data["detail"])
    }
    assert mail.outbox == []


def test_sends_nothing_when_email_is_disabled(
    user: User, settings: Any, caplog: pytest.LogCaptureFixture
) -> None:
    settings.EMAIL_ENABLED = False

    assert request_reset() == 202
    assert mail.outbox == []
    assert "EMAIL_ENABLED" in caplog.text


def test_mail_server_failure_does_not_change_the_response(
    user: User, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fail(*args: object) -> None:
        raise ConnectionRefusedError

    monkeypatch.setattr("app.access.adapter.outbound.mail.django_password_reset_mail.send_mail", fail)

    assert request_reset() == 202


@pytest.mark.parametrize(
    "override",
    [{"token": "bad-token"}, {"uid": "!!!"}, {"uid": "YWJj"}, {"uid": "OTk5OTk5OTk5OTk5OTk5OTk5OTk5OTk5"}],
)
def test_rejects_an_invalid_link(user: User, override: dict[str, str]) -> None:
    request_reset()

    assert confirm({**link_params(), **override}) == (400, "access.invalid_password_reset_token")


def test_rejects_the_link_of_a_blocked_account(user: User) -> None:
    request_reset()
    User.objects.filter(pk=user.pk).update(is_active=False)

    assert confirm(link_params()) == (400, "access.invalid_password_reset_token")


def test_rejects_a_weak_password_with_messages(user: User) -> None:
    request_reset()

    response = APIClient().post(CONFIRM_URL, {**link_params(), "new_password": "123"}, format="json")

    assert response.status_code == 400
    assert response.data["code"] == "access.weak_password"
    assert response.data["params"]["messages"]
    user.refresh_from_db()
    assert user.check_password(OLD_PASSWORD)


@pytest.mark.parametrize("url", [REQUEST_URL, CONFIRM_URL])
def test_requires_a_csrf_token(url: str) -> None:
    assert APIClient(enforce_csrf_checks=True).post(url, {}, format="json").status_code == 403
