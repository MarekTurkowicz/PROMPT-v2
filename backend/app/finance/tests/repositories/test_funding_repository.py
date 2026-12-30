from collections.abc import Callable
from contextlib import AbstractContextManager as ContextManager
from dataclasses import replace
from datetime import UTC, date, datetime
from decimal import Decimal

import pytest

from app.finance.adapter.outbound.relational_db.models.funding import Funding as FundingModel
from app.finance.adapter.outbound.relational_db.models.project_funding import ProjectFunding
from app.finance.adapter.outbound.relational_db.models.task_template import TaskTemplate as TaskTemplateModel
from app.finance.adapter.outbound.relational_db.repositories.funding_repository import FundingRepository
from app.finance.core.domain.entities.funding import Funding
from app.finance.core.domain.entities.task_template import TaskTemplate
from app.finance.core.domain.enums.funding_type import FundingType
from app.finance.core.domain.exceptions import (
    FundingInUseError,
    FundingNotFoundError,
    InvalidFundingDatesError,
)
from app.finance.core.domain.value_objects.due_days import DueDays
from app.organization.adapter.outbound.relational_db.models.organization import Organization
from app.project.core.domain.enums.status_category import StatusCategory
from app.task.adapter.outbound.relational_db.models.task_status import TaskStatus
from app.task.core.domain.value_objects.estimated_hours import EstimatedHours
from app.task.core.domain.value_objects.priority import Priority

CreateFunding = Callable[..., FundingModel]
AttachToProject = Callable[..., ProjectFunding]

pytestmark = pytest.mark.django_db

# Collecting the related rows and deleting them must not grow with the number of fundings.
DELETE_MANY_QUERIES = 4

SAVEPOINT_QUERIES = 2


@pytest.fixture
def repository() -> FundingRepository:
    return FundingRepository()


# --- list and read


def test_returns_organization_fundings_ordered_by_name_then_id(
    repository: FundingRepository,
    organization_model: Organization,
    other_organization_model: Organization,
    create_funding_model: CreateFunding,
) -> None:
    create_funding_model(organization_model, "C")
    first_alpha = create_funding_model(organization_model, "A", description="first")
    bravo = create_funding_model(
        organization_model,
        "B",
        type=FundingType.GRANT.value,
        funder="Ministry",
        currency="EUR",
        start_date=date(2026, 1, 1),
        end_date=date(2026, 12, 31),
    )
    second_alpha = create_funding_model(organization_model, "A", description="second")
    create_funding_model(other_organization_model, "A")
    create_funding_model(None, "A")

    first = repository.get_funding_page_for_organization(organization_model.pk, limit=1, offset=0)
    page = repository.get_funding_page_for_organization(organization_model.pk, limit=2, offset=1)

    assert first.total == 4
    assert first.items[0].id == first_alpha.pk
    assert page.total == 4
    assert [(item.id, item.name) for item in page.items] == [(second_alpha.pk, "A"), (bravo.pk, "B")]
    assert page.items[0].description == "second"
    assert page.items[1].type is FundingType.GRANT
    assert page.items[1].funder == "Ministry"
    assert page.items[1].currency == "EUR"
    assert page.items[1].amount_total == Decimal("1000.00")
    assert page.items[1].end_date == date(2026, 12, 31)
    assert page.items[1].organization_id == organization_model.pk


def test_returns_empty_page_for_organization_without_fundings(
    repository: FundingRepository, organization_model: Organization
) -> None:
    page = repository.get_funding_page_for_organization(organization_model.pk, limit=10, offset=0)

    assert page.total == 0
    assert page.items == ()


def test_gets_funding_by_id(
    repository: FundingRepository, organization_model: Organization, create_funding_model: CreateFunding
) -> None:
    stored = create_funding_model(organization_model, "Grant", funder="Ministry")

    funding = repository.get_by_id(stored.pk)

    assert funding is not None
    assert funding.id == stored.pk
    assert funding.organization_id == organization_model.pk
    assert funding.funder == "Ministry"


def test_get_by_id_returns_none_for_missing_funding(repository: FundingRepository) -> None:
    assert repository.get_by_id(999_999) is None


def test_gets_fundings_by_ids(
    repository: FundingRepository, organization_model: Organization, create_funding_model: CreateFunding
) -> None:
    first = create_funding_model(organization_model, "A")
    second = create_funding_model(None, "B")
    create_funding_model(organization_model, "C")

    fundings = repository.get_by_ids((second.pk, first.pk, 999_999))

    assert [funding.id for funding in fundings] == [first.pk, second.pk]


def test_returns_ids_of_attached_and_detached_fundings(
    repository: FundingRepository,
    organization_model: Organization,
    create_funding_model: CreateFunding,
    attach_to_project: AttachToProject,
) -> None:
    attached = create_funding_model(organization_model, "Attached")
    detached = create_funding_model(organization_model, "Detached")
    free = create_funding_model(organization_model, "Free")
    attach_to_project(attached)
    attach_to_project(detached, detached_at=datetime(2026, 5, 1, tzinfo=UTC))

    ids = repository.get_attached_funding_ids((attached.pk, detached.pk, free.pk))

    assert ids == frozenset({attached.pk, detached.pk})


# --- create


def test_creates_funding(
    repository: FundingRepository, organization_model: Organization, make_funding: Callable[..., Funding]
) -> None:
    created = repository.create_obj(
        make_funding(
            id=None,
            organization_id=organization_model.pk,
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
    stored = FundingModel.objects.get(pk=created.id)
    assert stored.organization_id == organization_model.pk
    assert stored.type == "sponsorship"
    assert stored.amount_total == Decimal("1500.50")
    assert (stored.currency, stored.funder, stored.program) == ("EUR", "Company", "Program")
    assert stored.agreement_number == "A/1"
    assert stored.reporting_deadline == date(2026, 4, 1)
    assert stored.description == "Opis"


def test_create_ignores_given_id(
    repository: FundingRepository,
    organization_model: Organization,
    create_funding_model: CreateFunding,
    make_funding: Callable[..., Funding],
) -> None:
    existing = create_funding_model(organization_model, "Existing")

    created = repository.create_obj(
        make_funding(id=existing.pk, organization_id=organization_model.pk, name="New")
    )

    assert created.id != existing.pk
    assert FundingModel.objects.get(pk=existing.pk).name == "Existing"


# --- update


def test_updates_funding_and_keeps_created_at(
    repository: FundingRepository, organization_model: Organization, create_funding_model: CreateFunding
) -> None:
    stored = create_funding_model(organization_model, "Grant", funder="Ministry", end_date=date(2026, 12, 31))
    current = repository.get_by_id(stored.pk)
    assert current is not None

    updated = repository.update_obj(
        replace(current, name="Renamed", amount_total=Decimal("2000.00"), end_date=None),
        ("name", "amount_total", "end_date"),
    )

    stored.refresh_from_db()
    assert updated.name == stored.name == "Renamed"
    assert stored.amount_total == Decimal("2000.00")
    assert stored.end_date is None
    assert stored.funder == "Ministry"
    assert stored.organization_id == organization_model.pk
    assert updated.created_at == current.created_at
    assert FundingModel.objects.count() == 1


def test_updates_and_reads_funding_in_one_query_each(
    repository: FundingRepository,
    organization_model: Organization,
    create_funding_model: CreateFunding,
    django_assert_num_queries: Callable[..., ContextManager[object]],
) -> None:
    current = repository.get_by_id(create_funding_model(organization_model, "Grant").pk)
    assert current is not None

    with django_assert_num_queries(2 + SAVEPOINT_QUERIES):
        repository.update_obj(replace(current, name="Renamed"), ("name",))


def test_update_of_missing_funding_is_not_found(
    repository: FundingRepository, make_funding: Callable[..., Funding]
) -> None:
    with pytest.raises(FundingNotFoundError):
        repository.update_obj(make_funding(id=999_999, organization_id=None), ("name",))

    assert FundingModel.objects.count() == 0


def test_parallel_updates_of_different_fields_are_both_kept(
    repository: FundingRepository, organization_model: Organization, create_funding_model: CreateFunding
) -> None:
    read_before = repository.get_by_id(create_funding_model(organization_model, "Grant").pk)
    assert read_before is not None

    repository.update_obj(replace(read_before, description="New"), ("description",))
    updated = repository.update_obj(replace(read_before, name="Renamed"), ("name",))

    assert (updated.name, updated.description) == ("Renamed", "New")


@pytest.mark.parametrize("many", [False, True])
def test_end_date_before_a_start_date_changed_in_the_meantime_is_invalid(
    repository: FundingRepository,
    organization_model: Organization,
    create_funding_model: CreateFunding,
    many: bool,
) -> None:
    stored = create_funding_model(organization_model, "Grant", start_date=date(2026, 1, 1))
    read_before = repository.get_by_id(stored.pk)
    assert read_before is not None
    FundingModel.objects.filter(pk=stored.pk).update(start_date=date(2026, 9, 1))
    changed = replace(read_before, end_date=date(2026, 6, 30))

    with pytest.raises(InvalidFundingDatesError):
        if many:
            repository.update_many((changed,), ("end_date",))
        else:
            repository.update_obj(changed, ("end_date",))

    stored.refresh_from_db()
    assert stored.end_date is None


def test_updates_many_fundings_in_one_call(
    repository: FundingRepository, organization_model: Organization, create_funding_model: CreateFunding
) -> None:
    first = create_funding_model(organization_model, "A", funder="Old")
    second = create_funding_model(organization_model, "B")
    kept = create_funding_model(organization_model, "Kept", funder="Old")
    entities = repository.get_by_ids((first.pk, second.pk))

    repository.update_many(
        tuple(
            replace(entity, funder="Ministry", reporting_deadline=date(2027, 1, 31)) for entity in entities
        ),
        ("funder", "reporting_deadline"),
    )

    for model in (first, second, kept):
        model.refresh_from_db()
    assert (first.funder, second.funder, kept.funder) == ("Ministry", "Ministry", "Old")
    assert first.reporting_deadline == date(2027, 1, 31)
    assert first.name == "A"


def test_update_many_keeps_a_parallel_change_of_other_fields(
    repository: FundingRepository, organization_model: Organization, create_funding_model: CreateFunding
) -> None:
    stored = create_funding_model(organization_model, "Grant")
    (read_before,) = repository.get_by_ids((stored.pk,))
    FundingModel.objects.filter(pk=stored.pk).update(amount_total=Decimal("900.00"))

    repository.update_many((replace(read_before, funder="Ministry"),), ("funder",))

    stored.refresh_from_db()
    assert (stored.funder, stored.amount_total) == ("Ministry", Decimal("900.00"))


@pytest.mark.parametrize("count", [1, 3])
def test_reads_and_updates_many_fundings_in_one_query_each(
    repository: FundingRepository,
    organization_model: Organization,
    create_funding_model: CreateFunding,
    django_assert_num_queries: Callable[..., ContextManager[object]],
    count: int,
) -> None:
    ids = tuple(create_funding_model(organization_model, f"F{number}").pk for number in range(count))

    with django_assert_num_queries(1):
        fundings = repository.get_by_ids(ids)
    with django_assert_num_queries(1 + SAVEPOINT_QUERIES):
        repository.update_many(
            tuple(replace(funding, funder="Ministry") for funding in fundings), ("funder",)
        )


# --- delete


@pytest.mark.parametrize("count", [1, 3])
def test_deletes_many_fundings_in_a_fixed_number_of_queries(
    repository: FundingRepository,
    organization_model: Organization,
    create_funding_model: CreateFunding,
    django_assert_num_queries: Callable[..., ContextManager[object]],
    count: int,
) -> None:
    ids = tuple(create_funding_model(organization_model, f"F{number}").pk for number in range(count))

    with django_assert_num_queries(DELETE_MANY_QUERIES):
        repository.delete_many(ids)

    assert not FundingModel.objects.filter(pk__in=ids).exists()


def test_deletes_many_fundings_with_their_task_templates(
    repository: FundingRepository, organization_model: Organization, create_funding_model: CreateFunding
) -> None:
    first = create_funding_model(organization_model, "A")
    second = create_funding_model(organization_model, "B")
    kept = create_funding_model(organization_model, "Kept")
    TaskTemplateModel.objects.create(funding=first, title="Report", priority=3)

    repository.delete_many((first.pk, second.pk))

    assert list(FundingModel.objects.values_list("pk", flat=True)) == [kept.pk]
    assert TaskTemplateModel.objects.count() == 0


def test_delete_many_refuses_all_when_one_funding_is_attached(
    repository: FundingRepository,
    organization_model: Organization,
    create_funding_model: CreateFunding,
    attach_to_project: AttachToProject,
) -> None:
    free = create_funding_model(organization_model, "Free")
    attached = create_funding_model(organization_model, "Attached")
    attach_to_project(attached)

    with pytest.raises(FundingInUseError) as error:
        repository.delete_many((free.pk, attached.pk))

    assert error.value.code == "finance.funding_in_use"
    assert FundingModel.objects.count() == 2


# --- task templates


def test_returns_task_templates_of_one_funding_ordered_by_id(
    repository: FundingRepository, organization_model: Organization, create_funding_model: CreateFunding
) -> None:
    funding = create_funding_model(organization_model, "Grant")
    other = create_funding_model(organization_model, "Other")
    second = TaskTemplateModel.objects.create(funding=funding, title="B", priority=3)
    first = TaskTemplateModel.objects.create(
        funding=funding,
        title="A",
        priority=5,
        est_hours=Decimal("2.50"),
        due_days=14,
    )
    TaskTemplateModel.objects.create(funding=other, title="C", priority=3)

    templates = repository.get_task_template_list(funding.pk)

    assert [template.id for template in templates] == [second.pk, first.pk]
    assert templates[1].priority.value == 5
    assert templates[1].est_hours is not None
    assert templates[1].est_hours.value == Decimal("2.50")
    assert templates[1].due_days is not None
    assert templates[1].due_days.value == 14


def test_creates_task_template(
    repository: FundingRepository,
    organization_model: Organization,
    create_funding_model: CreateFunding,
    make_task_template: Callable[..., TaskTemplate],
) -> None:
    funding = create_funding_model(organization_model, "Grant")

    created = repository.create_task_template(
        make_task_template(
            id=None,
            funding_id=funding.pk,
            priority=Priority(4),
            est_hours=EstimatedHours(Decimal("2.50")),
            due_days=DueDays(7),
        )
    )

    assert created.id is not None
    stored = TaskTemplateModel.objects.get(pk=created.id)
    assert stored.funding_id == funding.pk
    assert stored.title == "Final report"
    assert stored.priority == 4
    assert stored.est_hours == Decimal("2.50")
    assert stored.due_days == 7


def test_gets_task_templates_by_ids_within_one_funding(
    repository: FundingRepository, organization_model: Organization, create_funding_model: CreateFunding
) -> None:
    funding = create_funding_model(organization_model, "Grant")
    other = create_funding_model(organization_model, "Other")
    second = TaskTemplateModel.objects.create(funding=funding, title="B", priority=3)
    first = TaskTemplateModel.objects.create(funding=funding, title="A", priority=3)
    foreign = TaskTemplateModel.objects.create(funding=other, title="C", priority=3)

    templates = repository.get_task_templates_by_ids(funding.pk, (first.pk, second.pk, foreign.pk, 999_999))

    assert [template.id for template in templates] == [second.pk, first.pk]


def test_updates_task_templates(
    repository: FundingRepository,
    organization_model: Organization,
    create_funding_model: CreateFunding,
) -> None:
    funding = create_funding_model(organization_model, "Grant")
    stored = TaskTemplateModel.objects.create(funding=funding, title="Report", priority=3, due_days=7)
    (template,) = repository.get_task_templates_by_ids(funding.pk, (stored.pk,))

    repository.update_task_templates(
        (replace(template, title="Annual report", priority=Priority(5), due_days=None),),
        ("title", "priority", "due_days"),
    )

    stored.refresh_from_db()
    assert stored.title == "Annual report"
    assert stored.priority == 5
    assert stored.due_days is None
    assert stored.funding_id == funding.pk


def test_updates_many_task_templates_in_one_query(
    repository: FundingRepository,
    organization_model: Organization,
    create_funding_model: CreateFunding,
    django_assert_num_queries: Callable[..., ContextManager[object]],
) -> None:
    funding = create_funding_model(organization_model, "Grant")
    for title in ("A", "B", "C"):
        TaskTemplateModel.objects.create(funding=funding, title=title, priority=3)
    templates = repository.get_task_template_list(funding.pk)

    with django_assert_num_queries(1):
        repository.update_task_templates(
            tuple(replace(t, priority=Priority(1)) for t in templates), ("priority",)
        )

    assert set(TaskTemplateModel.objects.values_list("priority", flat=True)) == {1}


def test_deletes_task_templates_only_within_the_funding(
    repository: FundingRepository, organization_model: Organization, create_funding_model: CreateFunding
) -> None:
    funding = create_funding_model(organization_model, "Grant")
    other = create_funding_model(organization_model, "Other")
    first = TaskTemplateModel.objects.create(funding=funding, title="A", priority=3)
    kept = TaskTemplateModel.objects.create(funding=funding, title="B", priority=3)
    foreign = TaskTemplateModel.objects.create(funding=other, title="C", priority=3)

    repository.delete_task_templates(funding.pk, (first.pk, foreign.pk))

    assert set(TaskTemplateModel.objects.values_list("pk", flat=True)) == {kept.pk, foreign.pk}


def test_update_task_templates_keeps_a_parallel_change_of_other_fields(
    repository: FundingRepository, organization_model: Organization, create_funding_model: CreateFunding
) -> None:
    funding = create_funding_model(organization_model, "Grant")
    stored = TaskTemplateModel.objects.create(funding=funding, title="Report", priority=3)
    (read_before,) = repository.get_task_templates_by_ids(funding.pk, (stored.pk,))
    TaskTemplateModel.objects.filter(pk=stored.pk).update(title="Annual report")

    repository.update_task_templates((replace(read_before, priority=Priority(1)),), ("priority",))

    stored.refresh_from_db()
    assert (stored.title, stored.priority) == ("Annual report", 1)


def test_template_keeps_its_category_and_survives_an_update_when_its_status_is_deleted(
    repository: FundingRepository, organization_model: Organization, create_funding_model: CreateFunding
) -> None:
    funding = create_funding_model(organization_model, "Grant")
    status = TaskStatus.objects.create(organization=organization_model, name="Review", category="in_progress")
    model = TaskTemplateModel.objects.create(
        funding=funding, title="Report", priority=3, status=status, status_category="in_progress"
    )

    (template,) = repository.get_task_template_list(funding.pk)
    repository.update_task_templates((replace(template, title="Final report"),), ("title",))
    model.refresh_from_db()
    assert (model.title, model.status_id, model.status_category) == ("Final report", status.pk, "in_progress")

    status.delete()
    (template,) = repository.get_task_template_list(funding.pk)
    assert (template.status_id, template.status_category) == (None, StatusCategory.IN_PROGRESS)
