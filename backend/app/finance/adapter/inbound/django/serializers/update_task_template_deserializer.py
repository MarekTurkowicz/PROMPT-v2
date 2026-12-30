from typing import Any

from rest_framework import serializers

from app.finance.core.ports.api.commands.update_task_template_command import UpdateTaskTemplateCommand
from app.task.core.domain.constants import TASK_DESCRIPTION_MAX_LENGTH


class UpdateTaskTemplateDeserializer(serializers.Serializer[UpdateTaskTemplateCommand]):
    # Only the sent fields change; the domain checks title, priority, hours and days.
    title = serializers.CharField(required=False)
    description = serializers.CharField(
        required=False, allow_blank=True, max_length=TASK_DESCRIPTION_MAX_LENGTH
    )
    priority = serializers.IntegerField(required=False)
    est_hours = serializers.DecimalField(max_digits=6, decimal_places=2, required=False, allow_null=True)
    due_days = serializers.IntegerField(required=False, allow_null=True)

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        if not attrs:
            raise serializers.ValidationError("At least one task template field is required.")
        return attrs

    def create_command(
        self, organization_id: int, funding_id: int, task_template_id: int
    ) -> UpdateTaskTemplateCommand:
        return UpdateTaskTemplateCommand(
            organization_id=organization_id,
            funding_id=funding_id,
            task_template_id=task_template_id,
            **self.validated_data,
        )
