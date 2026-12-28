from typing import Any

from rest_framework import serializers

from app.access.core.ports.api.commands.confirm_password_reset_command import (
    ConfirmPasswordResetCommand,
)


class PasswordResetConfirmDeserializer(serializers.Serializer[dict[str, Any]]):
    uid = serializers.CharField()
    token = serializers.CharField()
    new_password = serializers.CharField(trim_whitespace=False)

    def create_command(self) -> ConfirmPasswordResetCommand:
        return ConfirmPasswordResetCommand(**self.validated_data)
