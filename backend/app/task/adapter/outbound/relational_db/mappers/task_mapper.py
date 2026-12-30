from app.project.core.domain.enums.status_category import StatusCategory
from app.shared.core.ports.spi.db.base_mapper import BaseMapper
from app.task.adapter.outbound.relational_db.models.task import Task as TaskModel
from app.task.core.domain.entities.task import Task as TaskEntity
from app.task.core.domain.value_objects.estimated_hours import EstimatedHours
from app.task.core.domain.value_objects.priority import Priority


class TaskMapper(BaseMapper[TaskModel, TaskEntity]):
    @staticmethod
    def to_entity(model: TaskModel) -> TaskEntity:
        return TaskEntity(
            id=model.pk,
            project_id=model.project_id,
            status_id=model.status_id,
            status_category=StatusCategory(model.status_category),
            title=model.title,
            priority=Priority(model.priority),
            description=model.description,
            project_funding_id=model.project_funding_id,
            milestone_id=model.milestone_id,
            parent_id=model.parent_id,
            template_id=model.template_id,
            group_id=model.group_id,
            start_date=model.start_date,
            due_date=model.due_date,
            est_hours=None if model.est_hours is None else EstimatedHours(model.est_hours),
            created_at=model.created_at,
            updated_at=model.updated_at,
            previous_status_name=model.previous_status_name,
            created_by_id=model.created_by_id,
        )

    @staticmethod
    def to_model(entity: TaskEntity) -> TaskModel:
        model = TaskModel(
            project_id=entity.project_id,
            status_id=entity.status_id,
            status_category=entity.status_category.value,
            previous_status_name=entity.previous_status_name,
            created_by_id=entity.created_by_id,
            title=entity.title,
            priority=entity.priority.value,
            description=entity.description,
            project_funding_id=entity.project_funding_id,
            milestone_id=entity.milestone_id,
            parent_id=entity.parent_id,
            template_id=entity.template_id,
            group_id=entity.group_id,
            start_date=entity.start_date,
            due_date=entity.due_date,
            est_hours=None if entity.est_hours is None else entity.est_hours.value,
        )
        if entity.id is not None:
            model.pk = entity.id
        if entity.created_at is not None:
            model.created_at = entity.created_at
        if entity.updated_at is not None:
            model.updated_at = entity.updated_at
        return model
