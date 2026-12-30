from rest_framework import serializers

from app.shared.core.domain.constants import BULK_IDS_MAX
from app.task.core.ports.api.commands.delete_task_statuses_command import DeleteTaskStatusesCommand


class DeleteTaskStatusesDeserializer(serializers.Serializer[DeleteTaskStatusesCommand]):
    status_ids = serializers.CharField()
    new_default_status_id = serializers.IntegerField(required=False, min_value=1)

    def validate_status_ids(self, value: str) -> list[int]:
        parts = [part.strip() for part in value.split(",") if part.strip()]
        if not parts or len(parts) > BULK_IDS_MAX:
            raise serializers.ValidationError(f"Give between 1 and {BULK_IDS_MAX} comma-separated ids.")
        if not all(part.isascii() and part.isdigit() and int(part) > 0 for part in parts):
            raise serializers.ValidationError("Ids must be positive integers.")
        return [int(part) for part in parts]

    def create_command(self, organization_id: int) -> DeleteTaskStatusesCommand:
        return DeleteTaskStatusesCommand(
            organization_id,
            tuple(self.validated_data["status_ids"]),
            self.validated_data.get("new_default_status_id"),
        )
