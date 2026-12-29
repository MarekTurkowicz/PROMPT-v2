from datetime import date

from django.db import IntegrityError, transaction
from django.db.models import F, Q

from app.project.adapter.outbound.relational_db.models.project import Project as ProjectModel
from app.shared.core.domain.entity_list_page import EntityListPage
from app.task.adapter.outbound.relational_db.mappers.task_mapper import TaskMapper
from app.task.adapter.outbound.relational_db.models.task import Task as TaskModel
from app.task.adapter.outbound.relational_db.models.task_status import TaskStatus as TaskStatusModel
from app.task.core.domain.entities.task import Task
from app.task.core.domain.exceptions import (
    InvalidParentTaskError,
    InvalidTaskDatesError,
    InvalidTaskStatusError,
    TaskNotFoundError,
)
from app.task.core.ports.spi.db.repositories.task_port import TaskPort

DATES_CONSTRAINT = "task_dates_ok"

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
        with transaction.atomic():
            if task.status_id is not None:
                model.status_category = self._lock_active_status(task.status_id).category
            model.save(force_insert=True)
        return TaskMapper.to_entity(model)

    def update_obj(self, task: Task, fields: frozenset[str]) -> Task:
        model = TaskMapper.to_model(task)
        try:
            with transaction.atomic():
                if "parent_id" in fields and task.parent_id is not None:
                    self._lock_tree_and_check_parent(model.pk, task.project_id, task.parent_id)
                if "status_id" in fields and task.status_id is not None:
                    model.status_category = self._lock_active_status(task.status_id).category
                    fields |= {"status_category"}
                model.save(update_fields=[*fields, "updated_at"])
        except TaskModel.NotUpdated as error:
            raise TaskNotFoundError(model.pk) from error
        except IntegrityError as error:
            if DATES_CONSTRAINT in str(error):
                raise InvalidTaskDatesError(
                    (task.start_date, task.due_date),
                    "due date must be on or after the start date, which may have just been changed.",
                ) from error
            raise
        return TaskMapper.to_entity(TaskModel.objects.get(pk=model.pk))

    def _lock_tree_and_check_parent(self, task_id: int, project_id: int, parent_id: int) -> None:
        # The whole project, because parallel moves deeper in the tree share neither the task nor the parent.
        ProjectModel.objects.select_for_update(no_key=True).filter(pk=project_id).first()
        descendant_ids = {subtask.id for subtask in self.get_descendants(task_id)}
        if parent_id == task_id or parent_id in descendant_ids:
            raise InvalidParentTaskError(parent_id, "must not be the task itself or one of its subtasks.")

    def _lock_active_status(self, status_id: int) -> TaskStatusModel:
        # Locked, so the status cannot be deleted or archived before the task is saved.
        statuses = TaskStatusModel.objects.select_for_update(no_key=True)
        status = statuses.filter(pk=status_id, is_active=True).first()
        if status is None:
            raise InvalidTaskStatusError(status_id, "must be an active status available in the project.")
        return status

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
