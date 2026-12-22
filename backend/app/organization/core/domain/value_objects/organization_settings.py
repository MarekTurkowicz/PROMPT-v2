from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from app.organization.core.domain.constants import ISO_MONDAY, ISO_SUNDAY
from app.organization.core.domain.exceptions import (
    InvalidOrganizationSettingsStateError,
)


@dataclass(frozen=True)
class OrganizationSettings:
    timezone: str | None
    currency: str | None
    priority_levels: Sequence[str] | None
    working_days: Sequence[int] | None = None

    def __post_init__(self) -> None:
        self._validate_priority_levels()
        self._validate_working_days()

    def _validate_priority_levels(self) -> None:
        levels = self.priority_levels
        if levels is None:
            return
        if len(levels) < 3:
            raise InvalidOrganizationSettingsStateError(
                self, "priority_levels must contain more than/equal 3."
            )
        if any(level.strip() == "" for level in levels):
            raise InvalidOrganizationSettingsStateError(self, "priority_levels must contain non-empty values")

    def _validate_working_days(self) -> None:
        days = self.working_days
        if days is None:
            return
        if not days or any(day < ISO_MONDAY or day > ISO_SUNDAY for day in days):
            raise InvalidOrganizationSettingsStateError(
                self, f"working_days must be ISO weekdays from {ISO_MONDAY} to {ISO_SUNDAY}."
            )
        if len(set(days)) != len(days):
            raise InvalidOrganizationSettingsStateError(self, "working_days must not repeat a day.")
        object.__setattr__(self, "working_days", tuple(sorted(days)))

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
