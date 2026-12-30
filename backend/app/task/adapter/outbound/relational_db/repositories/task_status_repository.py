from collections.abc import Iterator
from contextlib import contextmanager

from django.db import IntegrityError, transaction
from django.db.models import Case, Count, ProtectedError, Q, Value, When
from django.utils import timezone

from app.organization.adapter.outbound.relational_db.models.organization import Organization
from app.task.adapter.outbound.relational_db.mappers.task_status_mapper import TaskStatusMapper
from app.task.adapter.outbound.relational_db.models.task import Task as TaskModel
from app.task.adapter.outbound.relational_db.models.task_status import TaskStatus as TaskStatusModel
from app.task.core.domain.entities.task_status import TaskStatus as TaskStatusEntity
from app.task.core.domain.exceptions import (
    DefaultTaskStatusRequiredError,
    InvalidDefaultTaskStatusError,
    TaskStatusNameTakenError,
    TaskStatusNotFoundError,
)
from app.task.core.ports.spi.db.repositories.task_status_port import TaskStatusPort

NAME_UNIQUE_CONSTRAINT = "task_status_name_unique"


_EDITABLE_FIELDS = ("name", "color", "is_default", "is_active")


class TaskStatusRepository(TaskStatusPort):
    def get_all_for_organization(self, organization_id: int) -> list[TaskStatusEntity]:
        models = TaskStatusModel.objects.filter(organization_id=organization_id, project__isnull=True)
        return [TaskStatusMapper.to_entity(model) for model in models.order_by("position", "id")]

    def get_task_counts(self, organization_id: int) -> dict[int, int]:
        rows = (
            TaskStatusModel.objects.filter(
                organization_id=organization_id, project__isnull=True, tasks__isnull=False
            )
            .order_by()
            .values_list("pk")
            .annotate(Count("tasks"))
        )
        return dict(rows)

    def create_obj(self, status: TaskStatusEntity) -> TaskStatusEntity:
        model = TaskStatusMapper.to_model(status)
        model.pk = None
        with _saving(status, status.is_default):
            model.save(force_insert=True)
        return TaskStatusMapper.to_entity(model)

    def update_obj(self, status: TaskStatusEntity, fields: tuple[str, ...]) -> TaskStatusEntity:
        model = TaskStatusMapper.to_model(status)
        values = {field: getattr(model, field) for field in _EDITABLE_FIELDS if field in fields}
        archives = values.get("is_active") is False
        sets_default = values.get("is_default") is True
        rows = TaskStatusModel.objects.filter(pk=model.pk)
        # Checked by the UPDATE itself, because the other flag may have changed since the read.
        if archives:
            rows = rows.filter(is_default=False)
        if sets_default and "is_active" not in values:
            rows = rows.filter(is_active=True)

        with _saving(status, sets_default):
            if values and not rows.update(**values):
                if not TaskStatusModel.objects.filter(pk=model.pk).exists():
                    raise TaskStatusNotFoundError(model.pk)
                if archives:
                    raise DefaultTaskStatusRequiredError(model.pk)
                raise InvalidDefaultTaskStatusError(status.name, "must be active.")
            saved = TaskStatusModel.objects.filter(pk=model.pk).first()
        if saved is None:
            raise TaskStatusNotFoundError(model.pk)
        return TaskStatusMapper.to_entity(saved)

    def set_order(self, status_ids: tuple[int, ...]) -> None:
        positions = [When(pk=status_id, then=Value(index)) for index, status_id in enumerate(status_ids)]
        if positions:
            TaskStatusModel.objects.filter(pk__in=status_ids).update(position=Case(*positions))

    def delete_and_clear_tasks(self, status_id: int) -> int:
        with transaction.atomic():
            # Locked, so no task can get this status between the two steps.
            status = TaskStatusModel.objects.select_for_update().filter(pk=status_id).first()
            if status is None:
                return 0
            cleared = TaskModel.objects.filter(status_id=status_id).update(
                status=None,
                status_category=status.category,
                previous_status_name=status.name,
                updated_at=timezone.now(),
            )
            status.delete()
        return cleared

    def delete_if_unused(self, status_id: int) -> bool:
        try:
            with transaction.atomic():
                TaskStatusModel.objects.select_for_update().filter(pk=status_id).first()
                TaskStatusModel.objects.filter(pk=status_id).delete()
        except ProtectedError:
            return False
        return True


@contextmanager
def _saving(status: TaskStatusEntity, sets_default: bool) -> Iterator[None]:
    try:
        with transaction.atomic():
            if sets_default:
                # Locked, so two requests cannot set two defaults at the same time.
                Organization.objects.select_for_update().filter(pk=status.organization_id).first()
                TaskStatusModel.objects.filter(
                    organization_id=status.organization_id, project__isnull=True, is_default=True
                ).exclude(Q(pk=status.id)).update(is_default=False)
            yield
    except IntegrityError as error:
        if NAME_UNIQUE_CONSTRAINT in str(error):
            raise TaskStatusNameTakenError(status.name) from error
        raise
