from rest_framework import serializers

from app.finance.core.domain.enums.funding_type import FundingType
from app.finance.core.ports.api.commands.create_funding_command import CreateFundingCommand


class CreateFundingDeserializer(serializers.Serializer[CreateFundingCommand]):
    # Lengths, amount precision and currency rules are checked by the entity, so errors carry finance codes.
    name = serializers.CharField(allow_blank=True)
    type = serializers.ChoiceField(
        choices=[funding_type.value for funding_type in FundingType],
        required=False,
        default=FundingType.INTERNAL.value,
    )
    amount_total = serializers.DecimalField(max_digits=None, decimal_places=None)
    currency = serializers.CharField(required=False, allow_blank=True, default="PLN")
    funder = serializers.CharField(required=False, allow_blank=True, default="")
    program = serializers.CharField(required=False, allow_blank=True, default="")
    agreement_number = serializers.CharField(required=False, allow_blank=True, default="")
    start_date = serializers.DateField(required=False, allow_null=True)
    end_date = serializers.DateField(required=False, allow_null=True)
    reporting_deadline = serializers.DateField(required=False, allow_null=True)
    description = serializers.CharField(required=False, allow_blank=True, default="")

    def create_command(self, organization_id: int) -> CreateFundingCommand:
        data = self.validated_data
        return CreateFundingCommand(
            organization_id=organization_id,
            name=data["name"],
            type=FundingType(data["type"]),
            amount_total=data["amount_total"],
            currency=data["currency"],
            funder=data["funder"],
            program=data["program"],
            agreement_number=data["agreement_number"],
            start_date=data.get("start_date"),
            end_date=data.get("end_date"),
            reporting_deadline=data.get("reporting_deadline"),
            description=data["description"],
        )
