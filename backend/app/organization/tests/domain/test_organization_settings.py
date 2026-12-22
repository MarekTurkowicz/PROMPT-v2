import pytest

from app.organization.core.domain.exceptions import InvalidOrganizationSettingsStateError
from app.organization.core.domain.value_objects.organization_settings import (
    OrganizationSettings,
)


def test_working_days_default_to_none() -> None:
    assert OrganizationSettings(None, None, None).working_days is None


def test_working_days_are_sorted() -> None:
    settings = OrganizationSettings(None, None, None, working_days=[5, 1, 3])
    assert settings.working_days == (1, 3, 5)


@pytest.mark.parametrize("days", [[], [0, 1], [1, 8], [1, 1, 2]])
def test_rejects_invalid_working_days(days: list[int]) -> None:
    with pytest.raises(InvalidOrganizationSettingsStateError):
        OrganizationSettings(None, None, None, working_days=days)
