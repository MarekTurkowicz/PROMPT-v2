from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_staff
from app.access.core.domain.entities.user import User
from app.access.core.ports.user_port import UserPort
from app.administration.core.ports.api.get_admin_user_list_port import GetAdminUserListPort
from app.administration.core.ports.api.queries.get_admin_list_query import GetAdminListQuery
from app.shared.core.domain.entity_list_page import EntityListPage
from app.shared.core.ports.api.actor import Actor


class GetAdminUserListUseCase(GetAdminUserListPort):
    def __init__(self, repository: UserPort, authorizer: Authorizer) -> None:
        self._repository = repository
        self._authorizer = authorizer

    @requires_staff
    def execute(self, actor: Actor, query: GetAdminListQuery) -> EntityListPage[User]:
        return self._repository.get_list(limit=query.limit, offset=query.offset)
