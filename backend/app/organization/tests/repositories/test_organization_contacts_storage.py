from dataclasses import replace

import pytest

from app.organization.adapter.outbound.relational_db.models.organization import (
    Organization as OrganizationModel,
)
from app.organization.adapter.outbound.relational_db.repositories.organization_repository import (
    OrganizationRepository,
)
from app.organization.core.domain.entities.organization import Organization
from app.organization.core.domain.exceptions import InvalidOrganizationSettingsDataError
from app.organization.core.domain.value_objects.organization_contacts import (
    ContactPerson,
    OrganizationContacts,
)
from app.organization.core.domain.value_objects.organization_settings import (
    OrganizationSettings,
)

pytestmark = pytest.mark.django_db


def test_contacts_round_trip_through_the_settings_json() -> None:
    repository = OrganizationRepository()
    created = repository.create_obj(
        Organization(
            id=None,
            name="Acme",
            tax_id=None,
            is_active=True,
            settings=OrganizationSettings(None, None, None),
        )
    )
    assert created.id is not None
    contacts = OrganizationContacts(
        main=ContactPerson(name="Jan Nowak", email="jan@acme.pl"),
        technical=ContactPerson(phone="+48 123 456 789"),
    )

    repository.update_obj(replace(created, settings=replace(created.settings, contacts=contacts)))

    stored = repository.get_by_id(created.id)
    assert stored is not None
    assert stored.settings.contacts == contacts


def test_settings_stored_without_contacts_have_none() -> None:
    model = OrganizationModel.objects.create(name="Acme", settings={"currency": "PLN"})
    stored = OrganizationRepository().get_by_id(model.pk)
    assert stored is not None
    assert stored.settings.contacts == OrganizationContacts()


@pytest.mark.parametrize("contacts", [["main"], {"main": "Jan"}, {"main": {"name": 1}}])
def test_malformed_stored_contacts_are_reported(contacts: object) -> None:
    model = OrganizationModel.objects.create(name="Acme", settings={"contacts": contacts})
    with pytest.raises(InvalidOrganizationSettingsDataError):
        OrganizationRepository().get_by_id(model.pk)
