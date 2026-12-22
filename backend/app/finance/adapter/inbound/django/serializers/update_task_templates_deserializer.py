from typing import Any

from rest_framework import serializers

from app.finance.core.ports.api.commands.update_task_templates_command import UpdateTaskTemplatesCommand
from app.shared.core.domain.constants import BULK_IDS_MAX


class UpdateTaskTemplatesDeserializer(serializers.Serializer[UpdateTaskTemplatesCommand]):
    task_template_ids = serializers.ListField(
        child=serializers.IntegerField(min_value=1), min_length=1, max_length=BULK_IDS_MAX
    )
    default_priority = serializers.IntegerField(required=False)
    default_est_hours = serializers.DecimalField(
        max_digits=6, decimal_places=2, required=False, allow_null=True
    )
    default_due_days = serializers.IntegerField(required=False, allow_null=True)

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        if set(attrs) == {"task_template_ids"}:
            raise serializers.ValidationError("At least one task template field is required.")
        return attrs

    def create_command(self, organization_id: int, funding_id: int) -> UpdateTaskTemplatesCommand:
        data = dict(self.validated_data)
        task_template_ids = tuple(data.pop("task_template_ids"))
        return UpdateTaskTemplatesCommand(
            organization_id=organization_id,
            funding_id=funding_id,
            task_template_ids=task_template_ids,
            **data,
        )
