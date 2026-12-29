from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from app.access.adapter.inbound.django.serializers.password_reset_confirm_deserializer import (
    PasswordResetConfirmDeserializer,
)
from app.access.adapter.inbound.django.serializers.password_reset_deserializer import (
    PasswordResetDeserializer,
)
from app.access.core.ports.api.confirm_password_reset_port import (
    ConfirmPasswordResetPort,
)
from app.access.core.ports.api.request_password_reset_port import (
    RequestPasswordResetPort,
)


@method_decorator(csrf_protect, name="dispatch")
class PasswordResetView(APIView):
    permission_classes = (AllowAny,)
    request_password_reset: RequestPasswordResetPort = None  # type: ignore[assignment]

    def post(self, request: Request, *args: object, **kwargs: object) -> Response:
        serializer = PasswordResetDeserializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.request_password_reset.execute(serializer.create_command())
        return Response(
            {"detail": "If an account with this email exists, a password reset link has been sent."},
            status=status.HTTP_202_ACCEPTED,
        )


@method_decorator(csrf_protect, name="dispatch")
class PasswordResetConfirmView(APIView):
    permission_classes = (AllowAny,)
    confirm_password_reset: ConfirmPasswordResetPort = None  # type: ignore[assignment]

    def post(self, request: Request, *args: object, **kwargs: object) -> Response:
        serializer = PasswordResetConfirmDeserializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.confirm_password_reset.execute(serializer.create_command())
        return Response(status=status.HTTP_204_NO_CONTENT)
