from typing import Any

from rest_framework import serializers

from app.finance.core.domain.enums.funding_type import FundingType
from app.finance.core.ports.api.commands.update_funding_command import UpdateFundingCommand


class UpdateFundingDeserializer(serializers.Serializer[UpdateFundingCommand]):
    # Only the sent fields change; lengths, amount and currency are checked by the entity.
    name = serializers.CharField(required=False, allow_blank=True)
    type = serializers.ChoiceField(
        choices=[funding_type.value for funding_type in FundingType],
        required=False,
    )
    amount_total = serializers.DecimalField(max_digits=None, decimal_places=None, required=False)
    currency = serializers.CharField(required=False, allow_blank=True)
    funder = serializers.CharField(required=False, allow_blank=True)
    program = serializers.CharField(required=False, allow_blank=True)
    agreement_number = serializers.CharField(required=False, allow_blank=True)
    start_date = serializers.DateField(required=False, allow_null=True)
    end_date = serializers.DateField(required=False, allow_null=True)
    reporting_deadline = serializers.DateField(required=False, allow_null=True)
    description = serializers.CharField(required=False, allow_blank=True)

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        if not attrs:
            raise serializers.ValidationError("At least one funding field is required.")
        return attrs

    def create_command(self, organization_id: int, funding_id: int) -> UpdateFundingCommand:
        data = dict(self.validated_data)
        if "type" in data:
            data["type"] = FundingType(data["type"])
        return UpdateFundingCommand(organization_id=organization_id, funding_id=funding_id, **data)
