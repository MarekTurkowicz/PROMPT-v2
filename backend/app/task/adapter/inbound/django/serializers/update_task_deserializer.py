from typing import Any

from rest_framework import serializers

from app.task.core.domain.constants import TASK_DESCRIPTION_MAX_LENGTH
from app.task.core.ports.api.commands.update_task_command import UpdateTaskCommand


class UpdateTaskDeserializer(serializers.Serializer[UpdateTaskCommand]):
    title = serializers.CharField(required=False)
    description = serializers.CharField(
        required=False, allow_blank=True, max_length=TASK_DESCRIPTION_MAX_LENGTH
    )
    priority = serializers.IntegerField(required=False)
    status_id = serializers.IntegerField(required=False, min_value=1)
    parent_id = serializers.IntegerField(required=False, allow_null=True, min_value=1)
    start_date = serializers.DateField(required=False, allow_null=True)
    due_date = serializers.DateField(required=False, allow_null=True)
    est_hours = serializers.DecimalField(max_digits=6, decimal_places=2, required=False, allow_null=True)

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        if not attrs:
            raise serializers.ValidationError("At least one task field is required.")
        return attrs

    def create_command(self, organization_id: int, task_id: int) -> UpdateTaskCommand:
        return UpdateTaskCommand(organization_id=organization_id, task_id=task_id, **self.validated_data)
