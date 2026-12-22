from datetime import date

from django.db import transaction
from django.db.models import F, Q

from app.shared.core.domain.entity_list_page import EntityListPage
from app.task.adapter.outbound.relational_db.mappers.task_mapper import TaskMapper
from app.task.adapter.outbound.relational_db.models.task import Task as TaskModel
from app.task.core.domain.entities.task import Task
from app.task.core.domain.exceptions import TaskNotFoundError
from app.task.core.ports.spi.db.repositories.task_port import TaskPort

# UNION instead of UNION ALL ends the recursion even if the data contained a cycle.
DESCENDANTS_SQL = """
WITH RECURSIVE descendant AS (
    SELECT id FROM task WHERE parent_id = %s
    UNION
    SELECT task.id FROM task JOIN descendant ON task.parent_id = descendant.id
)
SELECT task.* FROM task JOIN descendant USING (id) ORDER BY task.id
"""


class TaskRepository(TaskPort):
    def exists_in_organization(self, task_id: int, organization_id: int) -> bool:
        return TaskModel.objects.filter(pk=task_id, project__organization_id=organization_id).exists()

    def get_by_id(self, task_id: int) -> Task | None:
        model = TaskModel.objects.filter(pk=task_id).first()
        return None if model is None else TaskMapper.to_entity(model)

    def get_descendants(self, task_id: int) -> tuple[Task, ...]:
        return tuple(TaskMapper.to_entity(task) for task in TaskModel.objects.raw(DESCENDANTS_SQL, [task_id]))

    def create_obj(self, task: Task) -> Task:
        model = TaskMapper.to_model(task)
        model.pk = None
        model.save(force_insert=True)
        return TaskMapper.to_entity(model)

    def update_obj(self, task: Task, fields: frozenset[str]) -> Task:
        model = TaskMapper.to_model(task)
        try:
            with transaction.atomic():
                model.save(update_fields=[*fields, "updated_at"])
        except TaskModel.NotUpdated as error:
            raise TaskNotFoundError(model.pk) from error
        return TaskMapper.to_entity(TaskModel.objects.get(pk=model.pk))

    def get_task_page_for_organization(
        self,
        organization_id: int,
        today: date,
        project_id: int | None,
        only_overdue: bool,
        only_without_status: bool,
        limit: int,
        offset: int,
    ) -> EntityListPage[Task]:
        queryset = TaskModel.objects.filter(project__organization_id=organization_id)
        if project_id is not None:
            queryset = queryset.filter(project_id=project_id)
        if only_overdue:
            queryset = queryset.filter(due_date__lt=today)
        if only_without_status:
            queryset = queryset.filter(status__isnull=True)
        # False sorts first, so the tasks waiting for a status are at the top.
        queryset = queryset.annotate(has_status=Q(status__isnull=False)).order_by(
            "has_status", F("due_date").asc(nulls_last=True), "id"
        )
        total = queryset.count()
        items = tuple(TaskMapper.to_entity(task) for task in queryset[offset : offset + limit])
        return EntityListPage(items=items, total=total)
