from dataclasses import replace
from datetime import UTC, date, datetime
from decimal import Decimal

import pytest

from app.access.adapter.outbound.relational_db.models.user import User
from app.finance.adapter.outbound.relational_db.models.funding import Funding
from app.finance.adapter.outbound.relational_db.models.project_funding import ProjectFunding
from app.finance.adapter.outbound.relational_db.models.task_template import TaskTemplate
from app.finance.adapter.outbound.relational_db.repositories.funding_repository import (
    FundingRepository,
)
from app.finance.core.domain.entities.funding import Funding as FundingEntity
from app.finance.core.domain.enums.funding_type import FundingType
from app.finance.core.domain.exceptions import (
    FundingInUseError,
    FundingNotFoundError,
    InvalidFundingDatesError,
)
from app.organization.adapter.outbound.relational_db.models.organization import Organization
from app.organization.adapter.outbound.relational_db.models.organization_member import (
    OrganizationMember,
)
from app.project.adapter.outbound.relational_db.models.project import Project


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


@pytest.mark.django_db
def test_updates_funding_and_keeps_created_at() -> None:
    organization = Organization.objects.create(name="Acme")
    stored = create_funding(organization, "Grant", funder="Ministry", end_date=date(2026, 12, 31))
    repository = FundingRepository()
    current = repository.get_by_id(stored.pk)
    assert current is not None

    updated = repository.update_obj(
        replace(current, name="Renamed", amount_total=Decimal("2000.00"), end_date=None),
        ("name", "amount_total", "end_date"),
    )

    stored.refresh_from_db()
    assert updated.name == "Renamed"
    assert stored.name == "Renamed"
    assert stored.amount_total == Decimal("2000.00")
    assert stored.end_date is None
    assert stored.funder == "Ministry"
    assert stored.organization_id == organization.pk
    assert updated.created_at == current.created_at
    assert Funding.objects.count() == 1


@pytest.mark.django_db
def test_update_of_missing_funding_is_not_found() -> None:
    entity = FundingEntity(
        id=999_999,
        organization_id=None,
        type=FundingType.GRANT,
        name="Ghost",
        amount_total=Decimal("1.00"),
    )

    with pytest.raises(FundingNotFoundError):
        FundingRepository().update_obj(entity, ("name",))
    assert Funding.objects.count() == 0


def attach_to_project(funding: Funding, detached_at: datetime | None = None) -> None:
    organization = funding.organization
    assert organization is not None
    user = User.objects.create_user(email=f"owner{funding.pk}@example.com", password="secret-pass")
    owner = OrganizationMember.objects.create(organization=organization, user=user)
    project = Project.objects.create(organization=organization, owner=owner, name="Festival")
    ProjectFunding.objects.create(project=project, funding=funding, detached_at=detached_at)


@pytest.mark.django_db
def test_gets_fundings_by_ids() -> None:
    organization = Organization.objects.create(name="Acme")
    first = create_funding(organization, "A")
    second = create_funding(None, "B")
    create_funding(organization, "C")

    fundings = FundingRepository().get_by_ids((second.pk, first.pk, 999_999))

    assert [funding.id for funding in fundings] == [first.pk, second.pk]


@pytest.mark.django_db
def test_returns_ids_of_attached_and_detached_fundings() -> None:
    organization = Organization.objects.create(name="Acme")
    attached = create_funding(organization, "Attached")
    detached = create_funding(organization, "Detached")
    free = create_funding(organization, "Free")
    attach_to_project(attached)
    attach_to_project(detached, detached_at=datetime(2026, 5, 1, tzinfo=UTC))

    ids = FundingRepository().get_attached_funding_ids((attached.pk, detached.pk, free.pk))

    assert ids == frozenset({attached.pk, detached.pk})


@pytest.mark.django_db
def test_deletes_many_fundings_with_their_task_templates() -> None:
    organization = Organization.objects.create(name="Acme")
    first = create_funding(organization, "A")
    second = create_funding(organization, "B")
    kept = create_funding(organization, "Kept")
    TaskTemplate.objects.create(funding=first, title="Report", default_priority=3)

    FundingRepository().delete_many((first.pk, second.pk))

    assert list(Funding.objects.values_list("pk", flat=True)) == [kept.pk]
    assert TaskTemplate.objects.count() == 0


@pytest.mark.django_db
def test_delete_many_refuses_all_when_one_funding_is_attached() -> None:
    organization = Organization.objects.create(name="Acme")
    free = create_funding(organization, "Free")
    attached = create_funding(organization, "Attached")
    attach_to_project(attached)

    with pytest.raises(FundingInUseError) as error:
        FundingRepository().delete_many((free.pk, attached.pk))

    assert error.value.code == "finance.funding_in_use"
    assert Funding.objects.count() == 2


@pytest.mark.django_db
def test_updates_many_fundings_in_one_call() -> None:
    organization = Organization.objects.create(name="Acme")
    first = create_funding(organization, "A", funder="Old")
    second = create_funding(organization, "B")
    kept = create_funding(organization, "Kept", funder="Old")
    repository = FundingRepository()
    entities = repository.get_by_ids((first.pk, second.pk))

    repository.update_many(
        tuple(
            replace(entity, funder="Ministry", reporting_deadline=date(2027, 1, 31)) for entity in entities
        ),
        ("funder", "reporting_deadline"),
    )

    first.refresh_from_db()
    second.refresh_from_db()
    kept.refresh_from_db()
    assert (first.funder, second.funder, kept.funder) == ("Ministry", "Ministry", "Old")
    assert first.reporting_deadline == date(2027, 1, 31)
    assert first.name == "A"


@pytest.mark.django_db
def test_parallel_updates_of_different_fields_are_both_kept() -> None:
    stored = create_funding(None, "Grant")
    repository = FundingRepository()
    read_before = repository.get_by_id(stored.pk)
    assert read_before is not None

    repository.update_obj(replace(read_before, description="New"), ("description",))
    updated = repository.update_obj(replace(read_before, name="Renamed"), ("name",))

    assert (updated.name, updated.description) == ("Renamed", "New")


@pytest.mark.django_db
@pytest.mark.parametrize("many", [False, True])
def test_end_date_before_a_start_date_changed_in_the_meantime_is_invalid(many: bool) -> None:
    stored = create_funding(None, "Grant", start_date=date(2026, 1, 1))
    repository = FundingRepository()
    read_before = repository.get_by_id(stored.pk)
    assert read_before is not None
    Funding.objects.filter(pk=stored.pk).update(start_date=date(2026, 9, 1))
    changed = replace(read_before, end_date=date(2026, 6, 30))

    with pytest.raises(InvalidFundingDatesError):
        if many:
            repository.update_many((changed,), ("end_date",))
        else:
            repository.update_obj(changed, ("end_date",))

    stored.refresh_from_db()
    assert stored.end_date is None
