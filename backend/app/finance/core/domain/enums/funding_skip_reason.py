from enum import StrEnum


class FundingSkipReason(StrEnum):
    FUNDING_NOT_FOUND = "funding_not_found"
    FUNDING_IN_USE = "funding_in_use"
    INVALID_FUNDING_DATES = "invalid_funding_dates"
