from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.finance.core.application.funding_lookup import get_organization_funding
from app.finance.core.domain.enums.task_template_skip_reason import TaskTemplateSkipReason
from app.finance.core.domain.task_template_bulk_results import DeleteTaskTemplatesResult, SkippedTaskTemplate
from app.finance.core.ports.api.commands.delete_task_templates_command import DeleteTaskTemplatesCommand
from app.finance.core.ports.api.delete_task_templates_port import DeleteTaskTemplatesPort
from app.finance.core.ports.spi.db.repositories.funding_port import FundingPort
from app.shared.core.ports.api.actor import Actor


class DeleteTaskTemplatesUseCase(DeleteTaskTemplatesPort):
    def __init__(self, funding_repository: FundingPort, authorizer: Authorizer) -> None:
        self._funding_repository = funding_repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.DELETE_TASK_TEMPLATES)
    def execute(self, actor: Actor, command: DeleteTaskTemplatesCommand) -> DeleteTaskTemplatesResult:
        get_organization_funding(self._funding_repository, command.organization_id, command.funding_id)
        requested = tuple(dict.fromkeys(command.task_template_ids))
        found_ids = {
            template.id
            for template in self._funding_repository.get_task_templates_by_ids(command.funding_id, requested)
        }

        # Tasks already created from a template keep existing; only their link to the template goes.
        deleted = tuple(template_id for template_id in requested if template_id in found_ids)
        skipped = tuple(
            SkippedTaskTemplate(template_id, TaskTemplateSkipReason.TASK_TEMPLATE_NOT_FOUND)
            for template_id in requested
            if template_id not in found_ids
        )
        if deleted:
            self._funding_repository.delete_task_templates(command.funding_id, deleted)
        return DeleteTaskTemplatesResult(deleted_task_template_ids=deleted, skipped=skipped)
