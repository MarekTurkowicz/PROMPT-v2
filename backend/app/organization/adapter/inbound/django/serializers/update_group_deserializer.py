from typing import Any

from rest_framework import serializers

from app.organization.core.ports.api.commands.update_group_command import UpdateGroupCommand


class UpdateGroupDeserializer(serializers.Serializer[UpdateGroupCommand]):
    name = serializers.CharField(required=False)
    description = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    parent_id = serializers.IntegerField(required=False, allow_null=True, min_value=1)

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        if not attrs:
            raise serializers.ValidationError("At least one field is required.")
        return attrs

    def validate_description(self, value: str | None) -> str | None:
        return value if value and value.strip() else None

    def create_command(self, organization_id: int, group_id: int) -> UpdateGroupCommand:
        return UpdateGroupCommand(organization_id=organization_id, group_id=group_id, **self.validated_data)
