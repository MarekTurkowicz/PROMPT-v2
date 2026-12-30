import pytest

from app.organization.adapter.outbound.relational_db.mappers.organization_mapper import (
    OrganizationMapper,
)
from app.organization.core.domain.exceptions import (
    InvalidOrganizationSettingsDataError,
    InvalidOrganizationSettingsStateError,
)
from app.organization.core.domain.value_objects.organization_settings import (
    OrganizationSettings,
)


@pytest.mark.parametrize("months", [None, 1, 24])
def test_accepts_unset_or_positive_retention(months: int | None) -> None:
    settings = OrganizationSettings(None, None, None, activity_retention_months=months)
    assert settings.activity_retention_months == months


@pytest.mark.parametrize("months", [0, -1])
def test_rejects_retention_below_one_month(months: int) -> None:
    with pytest.raises(InvalidOrganizationSettingsStateError):
        OrganizationSettings(None, None, None, activity_retention_months=months)


@pytest.mark.parametrize("months", [None, 3])
def test_mapper_round_trips_retention(months: int | None) -> None:
    settings = OrganizationSettings(None, None, None, activity_retention_months=months)
    raw = OrganizationMapper._settings_to_model(settings)
    assert raw["activity_retention_months"] == months
    assert OrganizationMapper._settings_to_entity(raw) == settings


@pytest.mark.parametrize("months", ["3", 1.5, True])
def test_mapper_rejects_retention_that_is_not_an_integer(months: object) -> None:
    with pytest.raises(InvalidOrganizationSettingsDataError):
        OrganizationMapper._settings_to_entity({"activity_retention_months": months})
