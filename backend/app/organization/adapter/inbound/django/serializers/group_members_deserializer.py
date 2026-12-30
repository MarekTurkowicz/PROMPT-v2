from rest_framework import serializers

from app.organization.core.ports.api.commands.add_members_to_group_command import (
    AddMembersToGroupCommand,
)
from app.organization.core.ports.api.commands.remove_members_from_group_command import (
    RemoveMembersFromGroupCommand,
)
from app.shared.core.domain.constants import BULK_IDS_MAX, ID_MAX


class AddMembersToGroupDeserializer(serializers.Serializer[AddMembersToGroupCommand]):
    member_ids = serializers.ListField(
        child=serializers.IntegerField(min_value=1, max_value=ID_MAX), min_length=1, max_length=BULK_IDS_MAX
    )

    def create_command(self, organization_id: int, group_id: int) -> AddMembersToGroupCommand:
        return AddMembersToGroupCommand(organization_id, group_id, tuple(self.validated_data["member_ids"]))


class RemoveMembersFromGroupDeserializer(serializers.Serializer[RemoveMembersFromGroupCommand]):
    member_ids = serializers.CharField(allow_blank=True)

    def validate_member_ids(self, value: str) -> list[int]:
        parts = [part.strip() for part in value.split(",") if part.strip()]
        if not parts or len(parts) > BULK_IDS_MAX:
            raise serializers.ValidationError(f"Give between 1 and {BULK_IDS_MAX} comma-separated ids.")
        if not all(part.isascii() and part.isdigit() and 0 < int(part) <= ID_MAX for part in parts):
            raise serializers.ValidationError(f"Ids must be integers between 1 and {ID_MAX}.")
        return [int(part) for part in parts]

    def create_command(self, organization_id: int, group_id: int) -> RemoveMembersFromGroupCommand:
        return RemoveMembersFromGroupCommand(
            organization_id, group_id, tuple(self.validated_data["member_ids"])
        )
