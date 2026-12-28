from django.db.models import Count, Q

from app.project.adapter.outbound.relational_db.mappers.milestone_mapper import (
    MilestoneMapper,
)
from app.project.adapter.outbound.relational_db.mappers.project_mapper import (
    ProjectMapper,
)
from app.project.adapter.outbound.relational_db.models.milestone import (
    Milestone as MilestoneModel,
)
from app.project.adapter.outbound.relational_db.models.project import (
    Project as ProjectModel,
)
from app.project.core.domain.entities.milestone import Milestone as MilestoneEntity
from app.project.core.domain.entities.milestone_progress import MilestoneProgress
from app.project.core.domain.entities.project import Project as ProjectEntity
from app.project.core.domain.enums.status_category import StatusCategory
from app.project.core.ports.spi.db.repositories.project_port import ProjectPort
from app.shared.core.domain.entity_list_page import EntityListPage

COUNTED_CATEGORIES = tuple(
    category for category in StatusCategory if category is not StatusCategory.CANCELLED
)


class ProjectRepository(ProjectPort):
    def exists_in_organization(self, project_id: int, organization_id: int) -> bool:
        return ProjectModel.objects.filter(pk=project_id, organization_id=organization_id).exists()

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

    def get_milestone_page(
        self,
        project_id: int,
        limit: int,
        offset: int,
    ) -> EntityListPage[MilestoneProgress]:
        milestones = MilestoneModel.objects.filter(project_id=project_id)
        total = milestones.count()
        page = milestones.annotate(
            total_tasks=Count("tasks", filter=Q(tasks__status__category__in=COUNTED_CATEGORIES)),
            done_tasks=Count("tasks", filter=Q(tasks__status__category=StatusCategory.DONE)),
        ).order_by("position", "id")[offset : offset + limit]
        items = tuple(
            MilestoneProgress(
                milestone=MilestoneMapper.to_entity(milestone),
                done_tasks=milestone.done_tasks,
                total_tasks=milestone.total_tasks,
            )
            for milestone in page
        )
        return EntityListPage(items=items, total=total)

    def get_milestone(self, project_id: int, milestone_id: int) -> MilestoneEntity | None:
        model = MilestoneModel.objects.filter(pk=milestone_id, project_id=project_id).first()
        return None if model is None else MilestoneMapper.to_entity(model)

    def create_milestone(self, milestone: MilestoneEntity) -> MilestoneEntity:
        model = MilestoneMapper.to_model(milestone)
        model.pk = None
        model.save(force_insert=True)
        return MilestoneMapper.to_entity(model)

    def update_milestone(self, milestone: MilestoneEntity) -> MilestoneEntity:
        model = MilestoneMapper.to_model(milestone)
        model.save(force_update=True)
        return MilestoneMapper.to_entity(model)

    def delete_milestone(self, milestone_id: int) -> None:
        MilestoneModel.objects.filter(pk=milestone_id).delete()
