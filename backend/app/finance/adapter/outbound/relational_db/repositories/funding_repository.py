from collections.abc import Iterator
from contextlib import contextmanager

from django.db import IntegrityError, transaction
from django.db.models import ProtectedError

from app.finance.adapter.outbound.relational_db.mappers.funding_mapper import FundingMapper
from app.finance.adapter.outbound.relational_db.mappers.task_template_mapper import (
    TaskTemplateMapper,
)
from app.finance.adapter.outbound.relational_db.models.funding import FUNDING_DATES_CONSTRAINT
from app.finance.adapter.outbound.relational_db.models.funding import Funding as FundingModel
from app.finance.adapter.outbound.relational_db.models.project_funding import (
    ProjectFunding as ProjectFundingModel,
)
from app.finance.adapter.outbound.relational_db.models.task_template import (
    TaskTemplate as TaskTemplateModel,
)
from app.finance.core.domain.entities.funding import Funding as FundingEntity
from app.finance.core.domain.entities.task_template import TaskTemplate as TaskTemplateEntity
from app.finance.core.domain.exceptions import (
    FundingInUseError,
    FundingNotFoundError,
    InvalidFundingDatesError,
)
from app.finance.core.ports.spi.db.repositories.funding_port import FundingPort
from app.shared.core.domain.entity_list_page import EntityListPage

_EDITABLE_FIELDS = [
    "type",
    "name",
    "amount_total",
    "currency",
    "funder",
    "program",
    "agreement_number",
    "start_date",
    "end_date",
    "reporting_deadline",
    "description",
]


_TASK_TEMPLATE_EDITABLE_FIELDS = [
    "title",
    "description",
    "priority",
    "est_hours",
    "due_days",
]


@contextmanager
def _date_conflicts_as_domain_errors(fundings: tuple[FundingEntity, ...]) -> Iterator[None]:
    try:
        with transaction.atomic():
            yield
    except IntegrityError as error:
        if FUNDING_DATES_CONSTRAINT in str(error):
            raise InvalidFundingDatesError(
                tuple((funding.start_date, funding.end_date) for funding in fundings),
                "end date must be on or after the start date, which may have just been changed.",
            ) from error
        raise


class FundingRepository(FundingPort):
    def get_funding_page_for_organization(
        self,
        organization_id: int,
        limit: int,
        offset: int,
    ) -> EntityListPage[FundingEntity]:
        queryset = FundingModel.objects.filter(organization_id=organization_id).order_by("name", "id")
        total = queryset.count()
        items = tuple(FundingMapper.to_entity(funding) for funding in queryset[offset : offset + limit])
        return EntityListPage(items=items, total=total)

    def get_by_id(self, funding_id: int) -> FundingEntity | None:
        model = FundingModel.objects.filter(pk=funding_id).first()
        return None if model is None else FundingMapper.to_entity(model)

    def create_obj(self, funding_entity: FundingEntity) -> FundingEntity:
        model = FundingMapper.to_model(funding_entity)
        model.pk = None
        model.save(force_insert=True)
        return FundingMapper.to_entity(model)

    def update_obj(self, funding_entity: FundingEntity, fields: tuple[str, ...]) -> FundingEntity:
        model = FundingMapper.to_model(funding_entity)
        values = {field: getattr(model, field) for field in _EDITABLE_FIELDS if field in fields}
        with _date_conflicts_as_domain_errors((funding_entity,)):
            FundingModel.objects.filter(pk=model.pk).update(**values)
        # Read again, so the answer also has the fields changed by a parallel request.
        updated = FundingModel.objects.filter(pk=model.pk).first()
        if updated is None:
            raise FundingNotFoundError(funding_entity.id or 0)
        return FundingMapper.to_entity(updated)

    def update_many(self, funding_entities: tuple[FundingEntity, ...], fields: tuple[str, ...]) -> None:
        # Only the changed columns are written, so a parallel edit of other fields is not undone.
        columns = [field for field in _EDITABLE_FIELDS if field in fields]
        if not columns:
            return
        models = [FundingMapper.to_model(entity) for entity in funding_entities]
        with _date_conflicts_as_domain_errors(funding_entities):
            FundingModel.objects.bulk_update(models, fields=columns)

    def get_by_ids(self, funding_ids: tuple[int, ...]) -> tuple[FundingEntity, ...]:
        models = FundingModel.objects.filter(pk__in=funding_ids).order_by("id")
        return tuple(FundingMapper.to_entity(model) for model in models)

    def get_attached_funding_ids(self, funding_ids: tuple[int, ...]) -> frozenset[int]:
        # Detached project_funding rows count too: they keep the funding as history.
        attached = ProjectFundingModel.objects.filter(funding_id__in=funding_ids).values_list(
            "funding_id", flat=True
        )
        return frozenset(attached)

    def delete_many(self, funding_ids: tuple[int, ...]) -> None:
        try:
            FundingModel.objects.filter(pk__in=funding_ids).delete()
        except (ProtectedError, IntegrityError) as error:
            # Attached between the check and the delete; the whole request is refused.
            raise FundingInUseError from error

    def get_task_template_list(self, funding_id: int) -> tuple[TaskTemplateEntity, ...]:
        models = TaskTemplateModel.objects.filter(funding_id=funding_id).order_by("id")
        return tuple(TaskTemplateMapper.to_entity(model) for model in models)

    def create_task_template(self, template_entity: TaskTemplateEntity) -> TaskTemplateEntity:
        model = TaskTemplateMapper.to_model(template_entity)
        model.pk = None
        model.save(force_insert=True)
        return TaskTemplateMapper.to_entity(model)

    def get_task_templates_by_ids(
        self, funding_id: int, task_template_ids: tuple[int, ...]
    ) -> tuple[TaskTemplateEntity, ...]:
        models = TaskTemplateModel.objects.filter(funding_id=funding_id, pk__in=task_template_ids).order_by(
            "id"
        )
        return tuple(TaskTemplateMapper.to_entity(model) for model in models)

    def update_task_templates(
        self, template_entities: tuple[TaskTemplateEntity, ...], fields: tuple[str, ...]
    ) -> None:
        # Like update_many: only the sent columns, so a parallel edit of other fields stays.
        columns = [field for field in _TASK_TEMPLATE_EDITABLE_FIELDS if field in fields]
        if not columns:
            return
        models = [TaskTemplateMapper.to_model(entity) for entity in template_entities]
        TaskTemplateModel.objects.bulk_update(models, fields=columns)

    def delete_task_templates(self, funding_id: int, task_template_ids: tuple[int, ...]) -> None:
        TaskTemplateModel.objects.filter(funding_id=funding_id, pk__in=task_template_ids).delete()
