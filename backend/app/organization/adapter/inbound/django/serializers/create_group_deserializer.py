from rest_framework import serializers

from app.organization.core.ports.api.commands.create_group_command import CreateGroupCommand


class CreateGroupDeserializer(serializers.Serializer[CreateGroupCommand]):
    name = serializers.CharField()
    description = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    parent_id = serializers.IntegerField(required=False, allow_null=True, min_value=1)

    def validate_description(self, value: str | None) -> str | None:
        return value if value and value.strip() else None

    def create_command(self, organization_id: int) -> CreateGroupCommand:
        data = self.validated_data
        return CreateGroupCommand(
            organization_id=organization_id,
            name=data["name"],
            description=data.get("description"),
            parent_id=data.get("parent_id"),
        )
