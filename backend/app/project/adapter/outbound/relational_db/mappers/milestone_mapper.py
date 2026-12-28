from app.project.adapter.outbound.relational_db.models.milestone import Milestone as MilestoneModel
from app.project.core.domain.entities.milestone import Milestone as MilestoneEntity
from app.project.core.domain.enums.milestone_status import MilestoneStatus
from app.shared.core.ports.spi.db.base_mapper import BaseMapper


class MilestoneMapper(BaseMapper[MilestoneModel, MilestoneEntity]):
    @staticmethod
    def to_entity(model: MilestoneModel) -> MilestoneEntity:
        return MilestoneEntity(
            id=model.pk,
            project_id=model.project_id,
            name=model.name,
            status=MilestoneStatus(model.status),
            due_date=model.due_date,
            position=model.position,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    @staticmethod
    def to_model(entity: MilestoneEntity) -> MilestoneModel:
        model = MilestoneModel(
            project_id=entity.project_id,
            name=entity.name,
            status=entity.status.value,
            due_date=entity.due_date,
            position=entity.position,
        )
        if entity.id is not None:
            model.pk = entity.id
        if entity.created_at is not None:
            model.created_at = entity.created_at
        if entity.updated_at is not None:
            model.updated_at = entity.updated_at
        return model
