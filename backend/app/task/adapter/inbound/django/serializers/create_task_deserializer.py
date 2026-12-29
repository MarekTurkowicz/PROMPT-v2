from rest_framework import serializers

from app.task.core.domain.constants import TASK_DESCRIPTION_MAX_LENGTH
from app.task.core.ports.api.commands.create_task_command import CreateTaskCommand


class CreateTaskDeserializer(serializers.Serializer[CreateTaskCommand]):
    title = serializers.CharField()
    description = serializers.CharField(
        required=False, allow_blank=True, max_length=TASK_DESCRIPTION_MAX_LENGTH
    )
    priority = serializers.IntegerField(required=False)
    status_id = serializers.IntegerField(required=False, min_value=1)
    parent_id = serializers.IntegerField(required=False, allow_null=True, min_value=1)
    start_date = serializers.DateField(required=False, allow_null=True)
    due_date = serializers.DateField(required=False, allow_null=True)
    est_hours = serializers.DecimalField(max_digits=6, decimal_places=2, required=False, allow_null=True)

    def create_command(self, organization_id: int, project_id: int) -> CreateTaskCommand:
        return CreateTaskCommand(
            organization_id=organization_id, project_id=project_id, **self.validated_data
        )
