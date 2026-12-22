from dataclasses import dataclass

from app.finance.core.domain.enums.funding_skip_reason import FundingSkipReason


@dataclass(frozen=True, slots=True)
class SkippedFunding:
    funding_id: int
    reason: FundingSkipReason


@dataclass(frozen=True, slots=True)
class DeleteFundingsResult:
    deleted_funding_ids: tuple[int, ...]
    skipped: tuple[SkippedFunding, ...]


@dataclass(frozen=True, slots=True)
class UpdateFundingsResult:
    updated_funding_ids: tuple[int, ...]
    skipped: tuple[SkippedFunding, ...]
