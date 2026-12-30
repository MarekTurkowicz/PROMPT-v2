from dataclasses import replace

import pytest

from app.organization.adapter.outbound.relational_db.repositories.organization_repository import (
    OrganizationRepository,
)
from app.organization.core.domain.entities.organization import Organization
from app.organization.core.domain.exceptions import (
    OrganizationNotFoundError,
    TaxIdDuplicationError,
)
from app.organization.core.domain.value_objects.organization_settings import (
    OrganizationSettings,
)
from app.organization.core.domain.value_objects.organization_tax_id import (
    OrganizationTaxId,
)

TAX_ID = "5260250274"


def _organization(name: str, tax_id: str | None) -> Organization:
    return Organization(
        id=None,
        name=name,
        tax_id=None if tax_id is None else OrganizationTaxId(tax_id),
        is_active=True,
        settings=OrganizationSettings(None, None, None, working_days=[1, 2, 3, 4, 5]),
    )


@pytest.mark.django_db
def test_saves_and_reads_the_working_days() -> None:
    repository = OrganizationRepository()
    created = repository.create_obj(_organization("Acme", None))
    assert created.id is not None
    stored = repository.get_by_id(created.id)
    assert stored is not None
    assert stored.settings.working_days == (1, 2, 3, 4, 5)


@pytest.mark.django_db
def test_update_with_a_taken_tax_id_is_a_duplicate() -> None:
    repository = OrganizationRepository()
    repository.create_obj(_organization("Acme", TAX_ID))
    other = repository.create_obj(_organization("Other", None))
    with pytest.raises(TaxIdDuplicationError):
        repository.update_obj(replace(other, tax_id=OrganizationTaxId(TAX_ID)), frozenset({"tax_id"}))


@pytest.mark.django_db
def test_create_with_a_taken_tax_id_is_a_duplicate() -> None:
    repository = OrganizationRepository()
    repository.create_obj(_organization("Acme", TAX_ID))
    with pytest.raises(TaxIdDuplicationError):
        repository.create_obj(_organization("Other", TAX_ID))


@pytest.mark.django_db
def test_update_of_a_missing_organization_is_not_found() -> None:
    organization = replace(_organization("Acme", None), id=999_999)
    with pytest.raises(OrganizationNotFoundError):
        OrganizationRepository().update_obj(organization, frozenset({"name"}))


@pytest.mark.django_db
def test_parallel_updates_of_the_name_and_the_settings_are_both_kept() -> None:
    repository = OrganizationRepository()
    read_before = repository.create_obj(_organization("Acme", TAX_ID))
    settings = replace(read_before.settings, working_days=(1, 2))

    repository.update_obj(replace(read_before, settings=settings), frozenset({"settings"}))
    updated = repository.update_obj(replace(read_before, name="Acme Labs"), frozenset({"name"}))

    assert updated.name == "Acme Labs"
    assert updated.settings.working_days == (1, 2)
