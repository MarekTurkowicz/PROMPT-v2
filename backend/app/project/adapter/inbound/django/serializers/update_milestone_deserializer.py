from typing import Any

from rest_framework import serializers

from app.project.core.domain.enums.milestone_status import MilestoneStatus
from app.project.core.ports.api.commands.update_milestone_command import UpdateMilestoneCommand


class UpdateMilestoneDeserializer(serializers.Serializer[UpdateMilestoneCommand]):
    name = serializers.CharField(required=False, allow_blank=True)
    status = serializers.ChoiceField(choices=[status.value for status in MilestoneStatus], required=False)
    due_date = serializers.DateField(required=False, allow_null=True)
    position = serializers.IntegerField(required=False)

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        if not attrs:
            raise serializers.ValidationError("At least one milestone field is required.")
        return attrs

    def create_command(
        self, organization_id: int, project_id: int, milestone_id: int
    ) -> UpdateMilestoneCommand:
        data = dict(self.validated_data)
        if "status" in data:
            data["status"] = MilestoneStatus(data["status"])
        return UpdateMilestoneCommand(
            organization_id=organization_id,
            project_id=project_id,
            milestone_id=milestone_id,
            **data,
        )
