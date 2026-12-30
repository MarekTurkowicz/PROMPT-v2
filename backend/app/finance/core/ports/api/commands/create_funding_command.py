from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from app.finance.core.domain.enums.funding_type import FundingType


@dataclass(frozen=True, slots=True)
class CreateFundingCommand:
    organization_id: int
    name: str
    amount_total: Decimal
    type: FundingType = FundingType.INTERNAL
    currency: str | None = None
    funder: str = ""
    program: str = ""
    agreement_number: str = ""
    start_date: date | None = None
    end_date: date | None = None
    reporting_deadline: date | None = None
    description: str = ""
