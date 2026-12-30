from typing import Any

from rest_framework import serializers

from app.organization.core.ports.api.commands.update_organization_command import (
    UpdateOrganizationCommand,
)


class UpdateOrganizationDeserializer(serializers.Serializer[UpdateOrganizationCommand]):
    name = serializers.CharField(required=False)
    tax_id = serializers.CharField(required=False, allow_null=True, allow_blank=True)

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        if not attrs:
            raise serializers.ValidationError("At least one field is required.")
        return attrs

    def validate_tax_id(self, value: str | None) -> str | None:
        if value is None or not value.strip():
            return None
        return value

    def create_command(self, organization_id: int) -> UpdateOrganizationCommand:
        return UpdateOrganizationCommand(organization_id=organization_id, **self.validated_data)
