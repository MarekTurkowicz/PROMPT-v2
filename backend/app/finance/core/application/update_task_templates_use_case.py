from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.finance.core.application.funding_lookup import get_organization_funding
from app.finance.core.application.task_template_changes import (
    apply_task_template_changes,
    check_task_template_defaults,
)
from app.finance.core.domain.enums.task_template_skip_reason import TaskTemplateSkipReason
from app.finance.core.domain.task_template_bulk_results import SkippedTaskTemplate, UpdateTaskTemplatesResult
from app.finance.core.ports.api.commands.update_task_templates_command import UpdateTaskTemplatesCommand
from app.finance.core.ports.api.update_task_templates_port import UpdateTaskTemplatesPort
from app.finance.core.ports.spi.db.repositories.funding_port import FundingPort
from app.shared.core.ports.api.actor import Actor
from app.shared.core.ports.api.unset import UNSET


class UpdateTaskTemplatesUseCase(UpdateTaskTemplatesPort):
    def __init__(self, funding_repository: FundingPort, authorizer: Authorizer) -> None:
        self._funding_repository = funding_repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.UPDATE_TASK_TEMPLATES)
    def execute(self, actor: Actor, command: UpdateTaskTemplatesCommand) -> UpdateTaskTemplatesResult:
        get_organization_funding(self._funding_repository, command.organization_id, command.funding_id)
        # The values are the same for every template, so an invalid one rejects the whole request.
        check_task_template_defaults(
            default_priority=command.default_priority,
            default_est_hours=command.default_est_hours,
            default_due_days=command.default_due_days,
        )
        requested = tuple(dict.fromkeys(command.task_template_ids))
        found = {
            template.id: template
            for template in self._funding_repository.get_task_templates_by_ids(command.funding_id, requested)
        }

        updated = tuple(
            apply_task_template_changes(
                found[template_id],
                title=UNSET,
                description=UNSET,
                default_priority=command.default_priority,
                default_est_hours=command.default_est_hours,
                default_due_days=command.default_due_days,
            )
            for template_id in requested
            if template_id in found
        )
        skipped = tuple(
            SkippedTaskTemplate(template_id, TaskTemplateSkipReason.TASK_TEMPLATE_NOT_FOUND)
            for template_id in requested
            if template_id not in found
        )

        if updated:
            self._funding_repository.update_task_templates(updated)
        return UpdateTaskTemplatesResult(
            updated_task_template_ids=tuple(template.id for template in updated if template.id is not None),
            skipped=skipped,
        )
