from typing import Any

from rest_framework import serializers

from app.finance.core.domain.enums.funding_type import FundingType
from app.finance.core.ports.api.commands.update_fundings_command import UpdateFundingsCommand
from app.shared.core.domain.constants import BULK_IDS_MAX


class UpdateFundingsDeserializer(serializers.Serializer[UpdateFundingsCommand]):
    funding_ids = serializers.ListField(
        child=serializers.IntegerField(min_value=1), min_length=1, max_length=BULK_IDS_MAX
    )
    type = serializers.ChoiceField(
        choices=[funding_type.value for funding_type in FundingType],
        required=False,
    )
    funder = serializers.CharField(required=False, allow_blank=True)
    program = serializers.CharField(required=False, allow_blank=True)
    start_date = serializers.DateField(required=False, allow_null=True)
    end_date = serializers.DateField(required=False, allow_null=True)
    reporting_deadline = serializers.DateField(required=False, allow_null=True)

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        if set(attrs) == {"funding_ids"}:
            raise serializers.ValidationError("At least one funding field is required.")
        return attrs

    def create_command(self, organization_id: int) -> UpdateFundingsCommand:
        data = dict(self.validated_data)
        funding_ids = tuple(data.pop("funding_ids"))
        if "type" in data:
            data["type"] = FundingType(data["type"])
        return UpdateFundingsCommand(organization_id=organization_id, funding_ids=funding_ids, **data)
