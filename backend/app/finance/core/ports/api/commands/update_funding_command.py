from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from app.finance.core.domain.enums.funding_type import FundingType
from app.shared.core.ports.api.unset import UNSET, Unset


@dataclass(frozen=True, slots=True)
class UpdateFundingCommand:
    organization_id: int
    funding_id: int
    type: FundingType | Unset = UNSET
    name: str | Unset = UNSET
    amount_total: Decimal | Unset = UNSET
    currency: str | Unset = UNSET
    funder: str | Unset = UNSET
    program: str | Unset = UNSET
    agreement_number: str | Unset = UNSET
    start_date: date | None | Unset = UNSET
    end_date: date | None | Unset = UNSET
    reporting_deadline: date | None | Unset = UNSET
    description: str | Unset = UNSET
