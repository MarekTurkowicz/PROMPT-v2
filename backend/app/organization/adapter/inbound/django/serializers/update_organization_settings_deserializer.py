from typing import Any

from rest_framework import serializers

from app.organization.adapter.inbound.django.serializers.organization_contacts_deserializer import (
    OrganizationContactsDeserializer,
    create_contacts,
)
from app.organization.core.ports.api.commands.update_organization_settings_command import (
    UpdateOrganizationSettingsCommand,
)


# TODO Nie wywala z typowaniem błędu mypy ale z tego co wiem jest źle ze względu na create()
class UpdateOrganizationSettingsDeserializer(serializers.Serializer[UpdateOrganizationSettingsCommand]):
    timezone = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    currency = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    priority_levels = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        allow_null=True,
    )
    contacts = OrganizationContactsDeserializer(required=False, allow_null=True)

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        if not attrs:
            raise serializers.ValidationError("At least one settings field is required.")
        return attrs

    def validate_timezone(self, value: str | None) -> str | None:
        return _blank_to_none(value)

    def validate_currency(self, value: str | None) -> str | None:
        return _blank_to_none(value)

    def create_command(self, organization_id: int) -> UpdateOrganizationSettingsCommand:
        data = dict(self.validated_data)
        if "contacts" in data:
            data["contacts"] = create_contacts(data["contacts"])
        return UpdateOrganizationSettingsCommand(
            organization_id=organization_id,
            **data,
        )


def _blank_to_none(value: str | None) -> str | None:
    if value is None or not value.strip():
        return None
    return value
