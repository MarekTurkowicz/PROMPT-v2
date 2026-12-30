from rest_framework import serializers

from app.finance.core.ports.api.commands.delete_task_templates_command import DeleteTaskTemplatesCommand
from app.shared.core.domain.constants import BULK_IDS_MAX


class DeleteTaskTemplatesDeserializer(serializers.Serializer[DeleteTaskTemplatesCommand]):
    task_template_ids = serializers.CharField()

    def validate_task_template_ids(self, value: str) -> list[int]:
        parts = [part.strip() for part in value.split(",") if part.strip()]
        if not parts or len(parts) > BULK_IDS_MAX:
            raise serializers.ValidationError(f"Give between 1 and {BULK_IDS_MAX} comma-separated ids.")
        if not all(part.isascii() and part.isdigit() and int(part) > 0 for part in parts):
            raise serializers.ValidationError("Ids must be positive integers.")
        return [int(part) for part in parts]

    def create_command(self, organization_id: int, funding_id: int) -> DeleteTaskTemplatesCommand:
        return DeleteTaskTemplatesCommand(
            organization_id, funding_id, tuple(self.validated_data["task_template_ids"])
        )
