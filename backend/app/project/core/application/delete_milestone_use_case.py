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
from app.project.core.ports.api.commands.delete_milestone_command import DeleteMilestoneCommand
from app.project.core.ports.api.delete_milestone_port import DeleteMilestonePort
from app.project.core.ports.spi.db.repositories.project_port import ProjectPort
from app.shared.core.ports.api.actor import Actor


class DeleteMilestoneUseCase(DeleteMilestonePort):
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
    def execute(self, actor: Actor, command: DeleteMilestoneCommand) -> None:
        milestone = get_project_milestone(
            self._project_repository,
            command.organization_id,
            command.project_id,
            command.milestone_id,
        )
        self._project_repository.delete_milestone(command.milestone_id)
        log_milestone_change(
            self._activity_log_repository,
            self._member_repository,
            actor,
            command.organization_id,
            command.milestone_id,
            ActivityAction.DELETED,
            {field: (value, None) for field, value in milestone_values(milestone).items()},
        )
