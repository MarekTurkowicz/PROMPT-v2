from typing import Protocol

from app.access.core.domain.entities.user import User
from app.administration.core.ports.api.queries.get_admin_list_query import GetAdminListQuery
from app.shared.core.domain.entity_list_page import EntityListPage
from app.shared.core.ports.api.actor import Actor


class GetAdminUserListPort(Protocol):
    def execute(self, actor: Actor, query: GetAdminListQuery) -> EntityListPage[User]: ...
