from app.finance.adapter.outbound.relational_db.models.task_template import (
    TaskTemplate as TaskTemplateModel,
)
from app.finance.core.domain.entities.task_template import TaskTemplate as TaskTemplateEntity
from app.finance.core.domain.value_objects.due_days import DueDays
from app.project.core.domain.enums.status_category import StatusCategory
from app.shared.core.ports.spi.db.base_mapper import BaseMapper
from app.task.core.domain.value_objects.estimated_hours import EstimatedHours
from app.task.core.domain.value_objects.priority import Priority


class TaskTemplateMapper(BaseMapper[TaskTemplateModel, TaskTemplateEntity]):
    @staticmethod
    def to_entity(model: TaskTemplateModel) -> TaskTemplateEntity:
        return TaskTemplateEntity(
            id=model.pk,
            funding_id=model.funding_id,
            title=model.title,
            description=model.description,
            priority=Priority(model.priority),
            status_id=model.status_id,
            status_category=StatusCategory(model.status_category),
            est_hours=(None if model.est_hours is None else EstimatedHours(model.est_hours)),
            due_days=None if model.due_days is None else DueDays(model.due_days),
        )

    @staticmethod
    def to_model(entity: TaskTemplateEntity) -> TaskTemplateModel:
        model = TaskTemplateModel(
            funding_id=entity.funding_id,
            title=entity.title,
            description=entity.description,
            priority=entity.priority.value,
            status_id=entity.status_id,
            status_category=entity.status_category.value,
            est_hours=None if entity.est_hours is None else entity.est_hours.value,
            due_days=None if entity.due_days is None else entity.due_days.value,
        )
        if entity.id is not None:
            model.pk = entity.id
        return model
