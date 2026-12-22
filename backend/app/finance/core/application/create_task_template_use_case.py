from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.finance.core.application.funding_lookup import get_organization_funding
from app.finance.core.domain.entities.task_template import TaskTemplate
from app.finance.core.domain.value_objects.due_days import DueDays
from app.finance.core.ports.api.commands.create_task_template_command import CreateTaskTemplateCommand
from app.finance.core.ports.api.create_task_template_port import CreateTaskTemplatePort
from app.finance.core.ports.spi.db.repositories.funding_port import FundingPort
from app.shared.core.ports.api.actor import Actor
from app.task.core.domain.value_objects.estimated_hours import EstimatedHours
from app.task.core.domain.value_objects.priority import Priority


class CreateTaskTemplateUseCase(CreateTaskTemplatePort):
    def __init__(self, funding_repository: FundingPort, authorizer: Authorizer) -> None:
        self._funding_repository = funding_repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.CREATE_TASK_TEMPLATE)
    def execute(self, actor: Actor, command: CreateTaskTemplateCommand) -> TaskTemplate:
        get_organization_funding(self._funding_repository, command.organization_id, command.funding_id)

        template = TaskTemplate(
            id=None,
            funding_id=command.funding_id,
            title=command.title,
            description=command.description,
            priority=Priority(command.priority),
            est_hours=(None if command.est_hours is None else EstimatedHours(command.est_hours)),
            due_days=None if command.due_days is None else DueDays(command.due_days),
        )
        return self._funding_repository.create_task_template(template)
