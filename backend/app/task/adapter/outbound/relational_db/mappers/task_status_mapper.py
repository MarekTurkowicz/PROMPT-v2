from app.project.core.domain.enums.status_category import StatusCategory
from app.project.core.domain.value_objects.color import Color
from app.shared.core.domain.value_objects.position import Position
from app.shared.core.ports.spi.db.base_mapper import BaseMapper
from app.task.adapter.outbound.relational_db.models.task_status import TaskStatus as TaskStatusModel
from app.task.core.domain.entities.task_status import TaskStatus as TaskStatusEntity


class TaskStatusMapper(BaseMapper[TaskStatusModel, TaskStatusEntity]):
    @staticmethod
    def to_entity(model: TaskStatusModel) -> TaskStatusEntity:
        return TaskStatusEntity(
            id=model.pk,
            organization_id=model.organization_id,
            category=StatusCategory(model.category),
            name=model.name,
            color=Color(model.color),
            position=Position(model.position),
            is_default=model.is_default,
            is_active=model.is_active,
        )

    @staticmethod
    def to_model(entity: TaskStatusEntity) -> TaskStatusModel:
        model = TaskStatusModel(
            organization_id=entity.organization_id,
            category=entity.category.value,
            name=entity.name,
            color=entity.color.value,
            position=entity.position.value,
            is_default=entity.is_default,
            is_active=entity.is_active,
        )
        if entity.id is not None:
            model.pk = entity.id
        return model
