from app.project.adapter.outbound.relational_db.models.project import Project as ProjectModel
from app.project.core.domain.entities.project import Project as ProjectEntity
from app.project.core.domain.enums.project_status import ProjectStatus
from app.shared.core.ports.spi.db.base_mapper import BaseMapper


class ProjectMapper(BaseMapper[ProjectModel, ProjectEntity]):
    @staticmethod
    def to_entity(model: ProjectModel) -> ProjectEntity:
        return ProjectEntity(
            id=model.pk,
            organization_id=model.organization_id,
            owner_id=model.owner_id,
            name=model.name,
            status=ProjectStatus(model.status),
            description=model.description,
            start_date=model.start_date,
            end_date=model.end_date,
            hidden_status_ids=tuple(model.hidden_status_ids),
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    @staticmethod
    def to_model(entity: ProjectEntity) -> ProjectModel:
        model = ProjectModel(
            organization_id=entity.organization_id,
            owner_id=entity.owner_id,
            name=entity.name,
            status=entity.status.value,
            description=entity.description,
            start_date=entity.start_date,
            end_date=entity.end_date,
            hidden_status_ids=list(entity.hidden_status_ids),
        )
        if entity.id is not None:
            model.pk = entity.id
        if entity.created_at is not None:
            model.created_at = entity.created_at
        if entity.updated_at is not None:
            model.updated_at = entity.updated_at
        return model
