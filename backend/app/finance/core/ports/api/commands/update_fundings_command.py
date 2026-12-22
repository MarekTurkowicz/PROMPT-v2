from dataclasses import dataclass
from datetime import date

from app.finance.core.domain.enums.funding_type import FundingType
from app.shared.core.ports.api.unset import UNSET, Unset


@dataclass(frozen=True, slots=True)
class UpdateFundingsCommand:
    """The same change for every selected funding; fields that differ per funding are left out."""

    organization_id: int
    funding_ids: tuple[int, ...]
    type: FundingType | Unset = UNSET
    funder: str | Unset = UNSET
    program: str | Unset = UNSET
    start_date: date | None | Unset = UNSET
    end_date: date | None | Unset = UNSET
    reporting_deadline: date | None | Unset = UNSET
