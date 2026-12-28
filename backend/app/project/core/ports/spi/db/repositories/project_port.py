from typing import Protocol

from app.project.core.domain.entities.milestone import Milestone
from app.project.core.domain.entities.milestone_progress import MilestoneProgress
from app.project.core.domain.entities.project import Project
from app.shared.core.domain.entity_list_page import EntityListPage


class ProjectPort(Protocol):
    def exists_in_organization(self, project_id: int, organization_id: int) -> bool: ...

    def get_project_page_for_organization(
        self,
        organization_id: int,
        limit: int,
        offset: int,
    ) -> EntityListPage[Project]: ...

    def create_obj(self, project_entity: Project) -> Project: ...

    def get_milestone_page(
        self,
        project_id: int,
        limit: int,
        offset: int,
    ) -> EntityListPage[MilestoneProgress]: ...

    def get_milestone(self, project_id: int, milestone_id: int) -> Milestone | None: ...

    def create_milestone(self, milestone: Milestone) -> Milestone: ...

    def update_milestone(self, milestone: Milestone) -> Milestone: ...

    def delete_milestone(self, milestone_id: int) -> None: ...
