from dataclasses import replace
from typing import Any

from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.activity.core.domain.enums.activity_action import ActivityAction
from app.activity.core.ports.spi.db.repositories.activity_log_port import ActivityLogPort
from app.organization.core.ports.spi.db.repositories.organization_member_port import (
    OrganizationMemberPort,
)
from app.project.core.application.milestone_support import (
    get_project_milestone,
    log_milestone_change,
    milestone_values,
)
from app.project.core.domain.entities.milestone import Milestone
from app.project.core.ports.api.commands.update_milestone_command import UpdateMilestoneCommand
from app.project.core.ports.api.update_milestone_port import UpdateMilestonePort
from app.project.core.ports.spi.db.repositories.project_port import ProjectPort
from app.shared.core.ports.api.actor import Actor
from app.shared.core.utils import is_not_unset


class UpdateMilestoneUseCase(UpdateMilestonePort):
    def __init__(
        self,
        project_repository: ProjectPort,
        member_repository: OrganizationMemberPort,
        activity_log_repository: ActivityLogPort,
        authorizer: Authorizer,
    ) -> None:
        self._project_repository = project_repository
        self._member_repository = member_repository
        self._activity_log_repository = activity_log_repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.MANAGE_MILESTONES)
    def execute(self, actor: Actor, command: UpdateMilestoneCommand) -> Milestone:
        milestone = get_project_milestone(
            self._project_repository,
            command.organization_id,
            command.project_id,
            command.milestone_id,
        )
        sent: dict[str, Any] = {
            field: value
            for field in ("name", "status", "due_date", "position")
            if is_not_unset(value := getattr(command, field))
        }
        updated = replace(milestone, **sent)
        before = milestone_values(milestone)
        changes = {
            field: (before[field], value)
            for field, value in milestone_values(updated).items()
            if before[field] != value
        }
        if not changes:
            return milestone

        saved = self._project_repository.update_milestone(updated)
        log_milestone_change(
            self._activity_log_repository,
            self._member_repository,
            actor,
            command.organization_id,
            command.milestone_id,
            ActivityAction.UPDATED,
            changes,
        )
        return saved
