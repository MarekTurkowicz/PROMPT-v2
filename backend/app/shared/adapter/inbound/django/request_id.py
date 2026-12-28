import logging
import re
from collections.abc import Callable
from contextvars import ContextVar
from uuid import uuid4

from django.http import HttpRequest, HttpResponse

REQUEST_ID_HEADER = "X-Request-ID"
_SAFE_REQUEST_ID = re.compile(r"[A-Za-z0-9._-]{1,128}")

request_id_var: ContextVar[str | None] = ContextVar("request_id", default=None)
access_logger = logging.getLogger("app.request")


class RequestIdMiddleware:
    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        incoming = request.headers.get(REQUEST_ID_HEADER, "")
        request_id = incoming if _SAFE_REQUEST_ID.fullmatch(incoming) else uuid4().hex
        # Django logs 4xx/5xx responses after the middleware chain returns, with only the request at hand.
        request.META["request_id"] = request_id

        token = request_id_var.set(request_id)
        try:
            response = self.get_response(request)
            access_logger.info("%s %s %s", request.method, request.path, response.status_code)
        finally:
            request_id_var.reset(token)

        response[REQUEST_ID_HEADER] = request_id
        return response
