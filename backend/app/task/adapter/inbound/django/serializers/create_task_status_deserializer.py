from rest_framework import serializers

from app.project.core.domain.enums.status_category import StatusCategory
from app.task.core.domain.constants import TASK_STATUS_DEFAULT_COLOR
from app.task.core.ports.api.commands.create_task_status_command import CreateTaskStatusCommand


class CreateTaskStatusDeserializer(serializers.Serializer[CreateTaskStatusCommand]):
    name = serializers.CharField()
    category = serializers.ChoiceField(choices=[category.value for category in StatusCategory])
    color = serializers.CharField(required=False, default=TASK_STATUS_DEFAULT_COLOR)
    is_default = serializers.BooleanField(required=False, default=False)

    def create_command(self, organization_id: int) -> CreateTaskStatusCommand:
        data = self.validated_data
        return CreateTaskStatusCommand(
            organization_id=organization_id,
            name=data["name"],
            category=StatusCategory(data["category"]),
            color=data["color"],
            is_default=data["is_default"],
        )
