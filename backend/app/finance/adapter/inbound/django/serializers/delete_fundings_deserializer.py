from rest_framework import serializers

from app.finance.core.ports.api.commands.delete_fundings_command import DeleteFundingsCommand
from app.shared.core.domain.constants import BULK_IDS_MAX


class DeleteFundingsDeserializer(serializers.Serializer[DeleteFundingsCommand]):
    funding_ids = serializers.CharField()

    def validate_funding_ids(self, value: str) -> list[int]:
        parts = [part.strip() for part in value.split(",") if part.strip()]
        if not parts or len(parts) > BULK_IDS_MAX:
            raise serializers.ValidationError(f"Give between 1 and {BULK_IDS_MAX} comma-separated ids.")
        if not all(part.isascii() and part.isdigit() and int(part) > 0 for part in parts):
            raise serializers.ValidationError("Ids must be positive integers.")
        return [int(part) for part in parts]

    def create_command(self, organization_id: int) -> DeleteFundingsCommand:
        return DeleteFundingsCommand(organization_id, tuple(self.validated_data["funding_ids"]))
