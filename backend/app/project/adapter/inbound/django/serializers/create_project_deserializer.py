from rest_framework import serializers

from app.project.core.domain.constants import PROJECT_NAME_MAX_LENGTH
from app.project.core.domain.enums.project_status import ProjectStatus
from app.project.core.ports.api.commands.create_project_command import CreateProjectCommand


class CreateProjectDeserializer(serializers.Serializer[CreateProjectCommand]):
    name = serializers.CharField(max_length=PROJECT_NAME_MAX_LENGTH)
    description = serializers.CharField(required=False, allow_blank=True, default="")
    status = serializers.ChoiceField(
        choices=[status.value for status in ProjectStatus],
        required=False,
        default=ProjectStatus.PLANNED.value,
    )
    owner_id = serializers.IntegerField(min_value=1)
    start_date = serializers.DateField(required=False, allow_null=True)
    end_date = serializers.DateField(required=False, allow_null=True)

    def create_command(self, organization_id: int) -> CreateProjectCommand:
        data = self.validated_data
        return CreateProjectCommand(
            organization_id=organization_id,
            owner_id=data["owner_id"],
            name=data["name"],
            description=data["description"],
            status=ProjectStatus(data["status"]),
            start_date=data.get("start_date"),
            end_date=data.get("end_date"),
        )
