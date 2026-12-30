from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class DeleteFundingsCommand:
    organization_id: int
    funding_ids: tuple[int, ...]
