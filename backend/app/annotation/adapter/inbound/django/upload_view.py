from rest_framework import status
from rest_framework.exceptions import APIException, ParseError
from rest_framework.parsers import MultiPartParser
from rest_framework.request import Request
from rest_framework.views import APIView

from app.annotation.core.domain.constants import MAX_ATTACHMENT_SIZE

# Room for the multipart boundaries and headers around the file.
MAX_UPLOAD_REQUEST_SIZE = MAX_ATTACHMENT_SIZE + 1024 * 1024


class UploadTooLarge(APIException):
    status_code = status.HTTP_413_REQUEST_ENTITY_TOO_LARGE
    default_detail = "The uploaded file is too large."
    default_code = "upload_too_large"


class UploadView(APIView):
    parser_classes = (MultiPartParser,)

    def initial(self, request: Request, *args: object, **kwargs: object) -> None:
        # Has to run before the authentication: its CSRF check already reads the whole body.
        try:
            request_size = int(request.META.get("CONTENT_LENGTH") or 0)
        except ValueError as error:
            raise ParseError("The Content-Length header must be a number.") from error
        if request_size > MAX_UPLOAD_REQUEST_SIZE:
            raise UploadTooLarge()
        super().initial(request, *args, **kwargs)
