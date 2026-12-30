from app.project.adapter.outbound.relational_db.mappers.project_mapper import (
    ProjectMapper,
)
from app.project.adapter.outbound.relational_db.models.project import (
    Project as ProjectModel,
)
from app.project.core.domain.entities.project import Project as ProjectEntity
from app.project.core.ports.spi.db.repositories.project_port import ProjectPort
from app.shared.core.domain.entity_list_page import EntityListPage


class ProjectRepository(ProjectPort):
    def exists_in_organization(self, project_id: int, organization_id: int) -> bool:
        return ProjectModel.objects.filter(pk=project_id, organization_id=organization_id).exists()

    def get_by_id(self, project_id: int) -> ProjectEntity | None:
        model = ProjectModel.objects.filter(pk=project_id).first()
        return None if model is None else ProjectMapper.to_entity(model)

    def get_project_page_for_organization(
        self,
        organization_id: int,
        limit: int,
        offset: int,
    ) -> EntityListPage[ProjectEntity]:
        queryset = ProjectModel.objects.filter(organization_id=organization_id).order_by("name", "id")
        total = queryset.count()
        items = tuple(ProjectMapper.to_entity(project) for project in queryset[offset : offset + limit])
        return EntityListPage(items=items, total=total)

    def create_obj(self, project_entity: ProjectEntity) -> ProjectEntity:
        model = ProjectMapper.to_model(project_entity)
        model.pk = None
        model.save(force_insert=True)
        return ProjectMapper.to_entity(model)
