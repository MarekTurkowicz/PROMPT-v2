from datetime import date

from django.db.models import F, Q

from app.shared.core.domain.entity_list_page import EntityListPage
from app.task.adapter.outbound.relational_db.mappers.task_mapper import TaskMapper
from app.task.adapter.outbound.relational_db.models.task import Task as TaskModel
from app.task.core.domain.entities.task import Task
from app.task.core.ports.spi.db.repositories.task_port import TaskPort


class TaskRepository(TaskPort):
    def exists_in_organization(self, task_id: int, organization_id: int) -> bool:
        return TaskModel.objects.filter(pk=task_id, project__organization_id=organization_id).exists()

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
        queryset = TaskModel.objects.filter(project__organization_id=organization_id).select_related("status")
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
