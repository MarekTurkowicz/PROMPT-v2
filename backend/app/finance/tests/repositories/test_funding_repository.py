from datetime import date
from decimal import Decimal

import pytest

from app.finance.adapter.outbound.relational_db.models.funding import Funding
from app.finance.adapter.outbound.relational_db.repositories.funding_repository import (
    FundingRepository,
)
from app.finance.core.domain.entities.funding import Funding as FundingEntity
from app.finance.core.domain.enums.funding_type import FundingType
from app.organization.adapter.outbound.relational_db.models.organization import Organization


def create_funding(organization: Organization | None, name: str, **fields: object) -> Funding:
    return Funding.objects.create(
        organization=organization,
        name=name,
        amount_total=Decimal("1000.00"),
        **fields,
    )


@pytest.mark.django_db
def test_returns_organization_fundings_ordered_by_name_then_id() -> None:
    organization = Organization.objects.create(name="Acme")
    other = Organization.objects.create(name="Other")
    create_funding(organization, "C")
    first_alpha = create_funding(organization, "A", description="first")
    bravo = create_funding(
        organization,
        "B",
        type=FundingType.GRANT.value,
        funder="Ministry",
        currency="EUR",
        start_date=date(2026, 1, 1),
        end_date=date(2026, 12, 31),
    )
    second_alpha = create_funding(organization, "A", description="second")
    create_funding(other, "A")
    create_funding(None, "A")
    repository = FundingRepository()

    first = repository.get_funding_page_for_organization(organization.pk, limit=1, offset=0)
    page = repository.get_funding_page_for_organization(organization.pk, limit=2, offset=1)

    assert first.total == 4
    assert first.items[0].id == first_alpha.pk
    assert page.total == 4
    assert [(item.id, item.name) for item in page.items] == [
        (second_alpha.pk, "A"),
        (bravo.pk, "B"),
    ]
    assert page.items[0].description == "second"
    assert page.items[1].type is FundingType.GRANT
    assert page.items[1].funder == "Ministry"
    assert page.items[1].currency == "EUR"
    assert page.items[1].amount_total == Decimal("1000.00")
    assert page.items[1].end_date == date(2026, 12, 31)
    assert page.items[1].organization_id == organization.pk


@pytest.mark.django_db
def test_returns_empty_page_for_organization_without_fundings() -> None:
    organization = Organization.objects.create(name="Acme")

    page = FundingRepository().get_funding_page_for_organization(organization.pk, limit=10, offset=0)

    assert page.total == 0
    assert page.items == ()


@pytest.mark.django_db
def test_creates_funding() -> None:
    organization = Organization.objects.create(name="Acme")

    created = FundingRepository().create_obj(
        FundingEntity(
            id=None,
            organization_id=organization.pk,
            type=FundingType.SPONSORSHIP,
            name="  Sponsor  ",
            amount_total=Decimal("1500.50"),
            currency="EUR",
            funder="Company",
            program="Program",
            agreement_number="A/1",
            start_date=date(2026, 2, 1),
            end_date=date(2026, 3, 1),
            reporting_deadline=date(2026, 4, 1),
            description="Opis",
        )
    )

    assert created.id is not None
    assert created.created_at is not None
    assert created.name == "Sponsor"
    stored = Funding.objects.get(pk=created.id)
    assert stored.organization_id == organization.pk
    assert stored.type == "sponsorship"
    assert stored.amount_total == Decimal("1500.50")
    assert stored.currency == "EUR"
    assert stored.funder == "Company"
    assert stored.program == "Program"
    assert stored.agreement_number == "A/1"
    assert stored.reporting_deadline == date(2026, 4, 1)
    assert stored.description == "Opis"


@pytest.mark.django_db
def test_create_ignores_given_id() -> None:
    organization = Organization.objects.create(name="Acme")
    existing = create_funding(organization, "Existing")

    created = FundingRepository().create_obj(
        FundingEntity(
            id=existing.pk,
            organization_id=organization.pk,
            type=FundingType.DONATION,
            name="New",
            amount_total=Decimal("10.00"),
        )
    )

    assert created.id != existing.pk
    assert Funding.objects.get(pk=existing.pk).name == "Existing"


@pytest.mark.django_db
def test_gets_funding_by_id() -> None:
    organization = Organization.objects.create(name="Acme")
    stored = create_funding(organization, "Grant", funder="Ministry")

    funding = FundingRepository().get_by_id(stored.pk)

    assert funding is not None
    assert funding.id == stored.pk
    assert funding.organization_id == organization.pk
    assert funding.funder == "Ministry"


@pytest.mark.django_db
def test_get_by_id_returns_none_for_missing_funding() -> None:
    assert FundingRepository().get_by_id(999_999) is None
