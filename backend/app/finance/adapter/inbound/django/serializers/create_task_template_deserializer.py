from rest_framework import serializers

from app.finance.core.domain.constants import TASK_TEMPLATE_DEFAULT_PRIORITY
from app.finance.core.ports.api.commands.create_task_template_command import CreateTaskTemplateCommand
from app.task.core.domain.constants import TASK_DESCRIPTION_MAX_LENGTH


class CreateTaskTemplateDeserializer(serializers.Serializer[CreateTaskTemplateCommand]):
    # Title length, priority range, hours and days are checked by the domain, so errors carry its codes.
    title = serializers.CharField()
    description = serializers.CharField(
        required=False, allow_blank=True, default="", max_length=TASK_DESCRIPTION_MAX_LENGTH
    )
    priority = serializers.IntegerField(required=False, default=TASK_TEMPLATE_DEFAULT_PRIORITY)
    est_hours = serializers.DecimalField(max_digits=6, decimal_places=2, required=False, allow_null=True)
    due_days = serializers.IntegerField(required=False, allow_null=True)

    def create_command(self, organization_id: int, funding_id: int) -> CreateTaskTemplateCommand:
        data = self.validated_data
        return CreateTaskTemplateCommand(
            organization_id=organization_id,
            funding_id=funding_id,
            title=data["title"],
            description=data["description"],
            priority=data["priority"],
            est_hours=data.get("est_hours"),
            due_days=data.get("due_days"),
        )
