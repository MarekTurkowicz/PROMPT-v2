from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.finance.core.application.funding_lookup import get_organization_funding
from app.finance.core.application.task_template_changes import apply_task_template_changes
from app.finance.core.domain.entities.task_template import TaskTemplate
from app.finance.core.domain.exceptions import TaskTemplateNotFoundError
from app.finance.core.ports.api.commands.update_task_template_command import UpdateTaskTemplateCommand
from app.finance.core.ports.api.update_task_template_port import UpdateTaskTemplatePort
from app.finance.core.ports.spi.db.repositories.funding_port import FundingPort
from app.shared.core.ports.api.actor import Actor
from app.shared.core.ports.api.unset import UNSET


class UpdateTaskTemplateUseCase(UpdateTaskTemplatePort):
    def __init__(self, funding_repository: FundingPort, authorizer: Authorizer) -> None:
        self._funding_repository = funding_repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.UPDATE_TASK_TEMPLATE)
    def execute(self, actor: Actor, command: UpdateTaskTemplateCommand) -> TaskTemplate:
        get_organization_funding(self._funding_repository, command.organization_id, command.funding_id)
        # Looking it up inside the funding also hides a template of another funding.
        updated = apply_task_template_changes(
            self._get_template(command),
            title=command.title,
            description=command.description,
            priority=command.priority,
            est_hours=command.est_hours,
            due_days=command.due_days,
        )
        changed = tuple(
            name
            for name in ("title", "description", "priority", "est_hours", "due_days")
            if getattr(command, name) is not UNSET
        )
        self._funding_repository.update_task_templates((updated,), changed)
        # Read again, because the template may have been deleted or changed in the meantime.
        return self._get_template(command)

    def _get_template(self, command: UpdateTaskTemplateCommand) -> TaskTemplate:
        templates = self._funding_repository.get_task_templates_by_ids(
            command.funding_id, (command.task_template_id,)
        )
        if not templates:
            raise TaskTemplateNotFoundError(command.task_template_id)
        return templates[0]
