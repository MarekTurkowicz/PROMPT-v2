from typing import Protocol

from app.project.core.domain.entities.project import Project
from app.shared.core.domain.entity_list_page import EntityListPage


class ProjectPort(Protocol):
    def exists_in_organization(self, project_id: int, organization_id: int) -> bool: ...

    def get_by_id(self, project_id: int) -> Project | None: ...

    def get_project_page_for_organization(
        self,
        organization_id: int,
        limit: int,
        offset: int,
    ) -> EntityListPage[Project]: ...

    def create_obj(self, project_entity: Project) -> Project: ...
