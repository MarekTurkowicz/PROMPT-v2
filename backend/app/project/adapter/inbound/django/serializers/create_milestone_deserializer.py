from rest_framework import serializers

from app.project.core.domain.enums.milestone_status import MilestoneStatus
from app.project.core.ports.api.commands.create_milestone_command import CreateMilestoneCommand
from app.shared.core.domain.constants import POSITION_MIN


class CreateMilestoneDeserializer(serializers.Serializer[CreateMilestoneCommand]):
    name = serializers.CharField(allow_blank=True)
    status = serializers.ChoiceField(
        choices=[status.value for status in MilestoneStatus],
        required=False,
        default=MilestoneStatus.PLANNED.value,
    )
    due_date = serializers.DateField(required=False, allow_null=True)
    position = serializers.IntegerField(required=False, default=POSITION_MIN)

    def create_command(self, organization_id: int, project_id: int) -> CreateMilestoneCommand:
        data = self.validated_data
        return CreateMilestoneCommand(
            organization_id=organization_id,
            project_id=project_id,
            name=data["name"],
            status=MilestoneStatus(data["status"]),
            due_date=data.get("due_date"),
            position=data["position"],
        )
