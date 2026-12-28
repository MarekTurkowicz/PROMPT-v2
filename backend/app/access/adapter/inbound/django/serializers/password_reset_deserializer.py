from typing import Any

from rest_framework import serializers

from app.access.core.ports.api.commands.request_password_reset_command import (
    RequestPasswordResetCommand,
)


class PasswordResetDeserializer(serializers.Serializer[dict[str, Any]]):
    email = serializers.EmailField()

    def create_command(self) -> RequestPasswordResetCommand:
        return RequestPasswordResetCommand(**self.validated_data)
