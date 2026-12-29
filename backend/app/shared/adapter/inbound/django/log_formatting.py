import json
import logging
from datetime import UTC, datetime

from app.shared.adapter.inbound.django.request_id import request_id_var


class RequestIdFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        request = getattr(record, "request", None)
        record.request_id = request_id_var.get() or getattr(request, "META", {}).get("request_id")
        return True


class SkipServerAccessLines(logging.Filter):
    """Drops the access lines of runserver: they are written after the request id is gone."""

    def filter(self, record: logging.LogRecord) -> bool:
        return not hasattr(record, "status_code")


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        entry = {
            "timestamp": datetime.fromtimestamp(record.created, UTC).isoformat(timespec="milliseconds"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "request_id": getattr(record, "request_id", None),
        }
        if record.exc_info:
            entry["exception"] = self.formatException(record.exc_info)
        return json.dumps(entry)
