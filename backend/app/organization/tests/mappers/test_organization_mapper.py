import pytest

from app.organization.adapter.outbound.relational_db.mappers.organization_mapper import (
    OrganizationMapper,
)
from app.organization.core.domain.exceptions import InvalidOrganizationSettingsDataError
from app.organization.core.domain.value_objects.organization_settings import (
    OrganizationSettings,
)


def test_working_days_round_trip() -> None:
    settings = OrganizationSettings(None, None, None, working_days=[1, 2, 3, 4, 5])
    raw = OrganizationMapper._settings_to_model(settings)
    assert raw["working_days"] == [1, 2, 3, 4, 5]
    assert OrganizationMapper._settings_to_entity(raw) == settings


@pytest.mark.parametrize("days", ["12345", ["1"], [None], [True]])
def test_rejects_working_days_that_are_not_integers(days: object) -> None:
    with pytest.raises(InvalidOrganizationSettingsDataError):
        OrganizationMapper._settings_to_entity({"working_days": days})
