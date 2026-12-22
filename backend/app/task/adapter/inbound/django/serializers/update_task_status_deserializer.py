from typing import Any

from rest_framework import serializers

from app.task.core.ports.api.commands.update_task_status_command import UpdateTaskStatusCommand


class UpdateTaskStatusDeserializer(serializers.Serializer[UpdateTaskStatusCommand]):
    name = serializers.CharField(required=False)
    color = serializers.CharField(required=False)
    is_default = serializers.BooleanField(required=False)
    is_active = serializers.BooleanField(required=False)

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        if not attrs:
            raise serializers.ValidationError("At least one status field is required.")
        return attrs

    def create_command(self, organization_id: int, status_id: int) -> UpdateTaskStatusCommand:
        return UpdateTaskStatusCommand(
            organization_id=organization_id, status_id=status_id, **self.validated_data
        )
