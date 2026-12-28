from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.activity.core.domain.enums.activity_action import ActivityAction
from app.activity.core.ports.spi.db.repositories.activity_log_port import ActivityLogPort
from app.organization.core.ports.spi.db.repositories.organization_member_port import (
    OrganizationMemberPort,
)
from app.project.core.application.milestone_support import (
    check_project,
    log_milestone_change,
    milestone_values,
)
from app.project.core.domain.entities.milestone import Milestone
from app.project.core.ports.api.commands.create_milestone_command import CreateMilestoneCommand
from app.project.core.ports.api.create_milestone_port import CreateMilestonePort
from app.project.core.ports.spi.db.repositories.project_port import ProjectPort
from app.shared.core.ports.api.actor import Actor


class CreateMilestoneUseCase(CreateMilestonePort):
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
    def execute(self, actor: Actor, command: CreateMilestoneCommand) -> Milestone:
        check_project(self._project_repository, command.organization_id, command.project_id)
        milestone = self._project_repository.create_milestone(
            Milestone(
                id=None,
                project_id=command.project_id,
                name=command.name,
                status=command.status,
                due_date=command.due_date,
                position=command.position,
            )
        )
        if milestone.id is None:
            raise ValueError("The repository must return the saved milestone with an id.")
        log_milestone_change(
            self._activity_log_repository,
            self._member_repository,
            actor,
            command.organization_id,
            milestone.id,
            ActivityAction.CREATED,
            {field: (None, value) for field, value in milestone_values(milestone).items()},
        )
        return milestone
