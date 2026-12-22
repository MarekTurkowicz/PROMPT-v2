from app.finance.adapter.outbound.relational_db.models.task_template import (
    TaskTemplate as TaskTemplateModel,
)
from app.finance.core.domain.entities.task_template import TaskTemplate as TaskTemplateEntity
from app.finance.core.domain.value_objects.due_days import DueDays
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
            default_priority=Priority(model.default_priority),
            default_est_hours=(
                None if model.default_est_hours is None else EstimatedHours(model.default_est_hours)
            ),
            default_due_days=None if model.default_due_days is None else DueDays(model.default_due_days),
        )

    @staticmethod
    def to_model(entity: TaskTemplateEntity) -> TaskTemplateModel:
        # default_status is not managed by the domain yet, so the model leaves it as it is.
        model = TaskTemplateModel(
            funding_id=entity.funding_id,
            title=entity.title,
            description=entity.description,
            default_priority=entity.default_priority.value,
            default_est_hours=None if entity.default_est_hours is None else entity.default_est_hours.value,
            default_due_days=None if entity.default_due_days is None else entity.default_due_days.value,
        )
        if entity.id is not None:
            model.pk = entity.id
        return model
