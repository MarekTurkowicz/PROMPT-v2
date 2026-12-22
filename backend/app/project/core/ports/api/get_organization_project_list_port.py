from typing import Protocol

from app.project.core.domain.entities.project import Project
from app.project.core.ports.api.queries.get_organization_project_list_query import (
    GetOrganizationProjectListQuery,
)
from app.shared.core.domain.entity_list_page import EntityListPage
from app.shared.core.ports.api.actor import Actor


class GetOrganizationProjectListPort(Protocol):
    def execute(self, actor: Actor, query: GetOrganizationProjectListQuery) -> EntityListPage[Project]: ...
