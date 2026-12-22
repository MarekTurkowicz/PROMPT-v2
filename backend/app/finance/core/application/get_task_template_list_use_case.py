from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.finance.core.application.funding_lookup import get_organization_funding
from app.finance.core.domain.entities.task_template import TaskTemplate
from app.finance.core.ports.api.get_task_template_list_port import GetTaskTemplateListPort
from app.finance.core.ports.api.queries.get_task_template_list_query import GetTaskTemplateListQuery
from app.finance.core.ports.spi.db.repositories.funding_port import FundingPort
from app.shared.core.ports.api.actor import Actor


class GetTaskTemplateListUseCase(GetTaskTemplateListPort):
    def __init__(self, funding_repository: FundingPort, authorizer: Authorizer) -> None:
        self._funding_repository = funding_repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.GET_TASK_TEMPLATE_LIST)
    def execute(self, actor: Actor, query: GetTaskTemplateListQuery) -> tuple[TaskTemplate, ...]:
        get_organization_funding(self._funding_repository, query.organization_id, query.funding_id)
        return self._funding_repository.get_task_template_list(query.funding_id)
