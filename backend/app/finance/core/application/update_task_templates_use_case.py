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
            priority=command.priority,
            est_hours=command.est_hours,
            due_days=command.due_days,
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
                priority=command.priority,
                est_hours=command.est_hours,
                due_days=command.due_days,
            )
            for template_id in requested
            if template_id in found
        )
        saved_ids: set[int | None] = set()
        if updated:
            changed = tuple(
                name for name in ("priority", "est_hours", "due_days") if getattr(command, name) is not UNSET
            )
            self._funding_repository.update_task_templates(updated, changed)
            # Read again, because a template may have been deleted in the meantime.
            saved = self._funding_repository.get_task_templates_by_ids(command.funding_id, requested)
            saved_ids = {template.id for template in saved}

        return UpdateTaskTemplatesResult(
            updated_task_template_ids=tuple(id_ for id_ in requested if id_ in saved_ids),
            skipped=tuple(
                SkippedTaskTemplate(id_, TaskTemplateSkipReason.TASK_TEMPLATE_NOT_FOUND)
                for id_ in requested
                if id_ not in saved_ids
            ),
        )
