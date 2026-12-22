from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.organization.core.domain.enums.member_status import MemberStatus
from app.organization.core.domain.exceptions import OrganizationNotFoundError
from app.organization.core.ports.spi.db.repositories.organization_member_port import (
    OrganizationMemberPort,
)
from app.organization.core.ports.spi.db.repositories.organization_port import (
    OrganizationPort,
)
from app.project.core.domain.entities.project import Project
from app.project.core.domain.exceptions import InvalidProjectOwnerError
from app.project.core.ports.api.commands.create_project_command import CreateProjectCommand
from app.project.core.ports.api.create_project_port import CreateProjectPort
from app.project.core.ports.spi.db.repositories.project_port import ProjectPort
from app.shared.core.ports.api.actor import Actor


class CreateProjectUseCase(CreateProjectPort):
    def __init__(
        self,
        organization_repository: OrganizationPort,
        member_repository: OrganizationMemberPort,
        project_repository: ProjectPort,
        authorizer: Authorizer,
    ) -> None:
        self._organization_repository = organization_repository
        self._member_repository = member_repository
        self._project_repository = project_repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.CREATE_PROJECT)
    def execute(self, actor: Actor, command: CreateProjectCommand) -> Project:
        if self._organization_repository.get_by_id(command.organization_id) is None:
            raise OrganizationNotFoundError(command.organization_id)

        owner = self._member_repository.get_by_id(command.owner_id)
        if (
            owner is None
            or owner.organization_id != command.organization_id
            or owner.status is not MemberStatus.ACTIVE
        ):
            raise InvalidProjectOwnerError(
                command.owner_id,
                "must be an active member of the organization.",
            )

        project = Project(
            id=None,
            organization_id=command.organization_id,
            owner_id=command.owner_id,
            name=command.name,
            status=command.status,
            description=command.description,
            start_date=command.start_date,
            end_date=command.end_date,
        )
        return self._project_repository.create_obj(project)
