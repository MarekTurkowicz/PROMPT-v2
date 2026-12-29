import io
import json
import logging
import sys
from collections.abc import Iterator

import pytest
from django.http import HttpRequest, HttpResponse
from django.test import Client, RequestFactory

from app.shared.adapter.inbound.django.log_formatting import (
    JsonFormatter,
    RequestIdFilter,
    SkipServerAccessLines,
)
from app.shared.adapter.inbound.django.request_id import RequestIdMiddleware

logger = logging.getLogger("app.test")


@pytest.fixture
def log_stream() -> Iterator[io.StringIO]:
    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    handler.addFilter(RequestIdFilter())
    handler.setFormatter(JsonFormatter())
    loggers = [logging.getLogger("app"), logging.getLogger("django")]
    for configured in loggers:
        configured.addHandler(handler)
    yield stream
    for configured in loggers:
        configured.removeHandler(handler)


def read_entries(stream: io.StringIO) -> list[dict[str, str | None]]:
    return [json.loads(line) for line in stream.getvalue().splitlines()]


def view(request: HttpRequest) -> HttpResponse:
    logger.info("first")
    logger.warning("second %s", "line")
    return HttpResponse()


def test_all_lines_of_a_request_carry_the_same_id(log_stream: io.StringIO) -> None:
    response = RequestIdMiddleware(view)(RequestFactory().get("/path/"))

    entries = read_entries(log_stream)
    assert [entry["message"] for entry in entries] == ["first", "second line", "GET /path/ 200"]
    assert {entry["request_id"] for entry in entries} == {response["X-Request-ID"]}


def test_line_outside_a_request_has_no_id(log_stream: io.StringIO) -> None:
    RequestIdMiddleware(view)(RequestFactory().get("/"))
    logger.info("after")

    assert read_entries(log_stream)[-1]["request_id"] is None


def test_each_request_gets_a_new_id() -> None:
    middleware = RequestIdMiddleware(view)

    first = middleware(RequestFactory().get("/"))
    second = middleware(RequestFactory().get("/"))

    assert first["X-Request-ID"] != second["X-Request-ID"]


def test_valid_incoming_id_is_kept() -> None:
    response = Client().get("/api/missing/", headers={"X-Request-ID": "abc-123_4.5"})

    assert response["X-Request-ID"] == "abc-123_4.5"


@pytest.mark.parametrize("incoming", ["", "a" * 129, "id\n", 'id\n{"level": "ERROR"}', "a b"])
def test_unsafe_incoming_id_is_replaced(incoming: str) -> None:
    request = RequestFactory().get("/", headers={"X-Request-ID": incoming})

    response = RequestIdMiddleware(view)(request)

    assert response["X-Request-ID"] != incoming
    assert len(response["X-Request-ID"]) == 32


def test_django_warning_logged_after_the_middleware_has_the_id(log_stream: io.StringIO) -> None:
    Client().get("/api/missing/", headers={"X-Request-ID": "trace-404"})

    entries = read_entries(log_stream)
    assert {entry["logger"] for entry in entries} == {"app.request", "django.request"}
    assert {entry["request_id"] for entry in entries} == {"trace-404"}


def test_formatter_writes_the_exception() -> None:
    try:
        raise ValueError("boom")
    except ValueError:
        record = logging.LogRecord("app.test", logging.ERROR, __file__, 1, "failed", None, sys.exc_info())

    entry = json.loads(JsonFormatter().format(record))

    assert set(entry) == {"timestamp", "level", "logger", "message", "request_id", "exception"}
    assert (entry["level"], entry["logger"], entry["message"]) == ("ERROR", "app.test", "failed")
    assert "ValueError: boom" in entry["exception"]


def test_only_access_lines_of_runserver_are_dropped() -> None:
    access = logging.makeLogRecord({"status_code": 200})
    other = logging.makeLogRecord({"msg": "Broken pipe"})

    assert not SkipServerAccessLines().filter(access)
    assert SkipServerAccessLines().filter(other)
