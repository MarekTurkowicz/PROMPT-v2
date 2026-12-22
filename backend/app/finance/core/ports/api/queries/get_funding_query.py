from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class GetFundingQuery:
    organization_id: int
    funding_id: int
