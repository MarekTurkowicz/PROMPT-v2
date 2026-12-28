from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from app.organization.core.domain.exceptions import (
    InvalidOrganizationSettingsStateError,
)


@dataclass(frozen=True)
class OrganizationSettings:
    timezone: str | None
    currency: str | None
    priority_levels: Sequence[str] | None
    activity_retention_months: int | None = None

    def __post_init__(self) -> None:
        months = self.activity_retention_months
        if months is not None and months < 1:
            raise InvalidOrganizationSettingsStateError(self, "activity_retention_months must be at least 1.")
        levels = self.priority_levels
        if levels is None:
            return
        if len(levels) < 3:
            raise InvalidOrganizationSettingsStateError(
                self, "priority_levels must contain more than/equal 3."
            )
        if any(level.strip() == "" for level in levels):
            raise InvalidOrganizationSettingsStateError(self, "priority_levels must contain non-empty values")

    def local_date(self, now: datetime) -> date:
        return now.astimezone(self._get_timezone(self.timezone)).date()

    @staticmethod
    def _get_timezone(timezone_name: str | None) -> ZoneInfo:
        if timezone_name is None or not timezone_name.strip():
            return ZoneInfo("UTC")
        try:
            return ZoneInfo(timezone_name)
        except ZoneInfoNotFoundError:
            return ZoneInfo("UTC")
