from rest_framework import serializers

from app.task.core.ports.api.commands.reorder_task_statuses_command import ReorderTaskStatusesCommand


class ReorderTaskStatusesDeserializer(serializers.Serializer[ReorderTaskStatusesCommand]):
    status_ids = serializers.ListField(child=serializers.IntegerField(min_value=1))

    def create_command(self, organization_id: int) -> ReorderTaskStatusesCommand:
        return ReorderTaskStatusesCommand(organization_id, tuple(self.validated_data["status_ids"]))
