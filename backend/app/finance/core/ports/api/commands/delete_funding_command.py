from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class DeleteFundingCommand:
    organization_id: int
    funding_id: int
