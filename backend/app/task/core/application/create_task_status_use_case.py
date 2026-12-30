from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.organization.core.domain.exceptions import OrganizationNotFoundError
from app.organization.core.ports.spi.db.repositories.organization_port import OrganizationPort
from app.project.core.domain.enums.status_category import StatusCategory
from app.project.core.domain.value_objects.color import Color
from app.shared.core.domain.value_objects.position import Position
from app.shared.core.ports.api.actor import Actor
from app.task.core.domain.entities.task_status import TaskStatus
from app.task.core.domain.exceptions import TaskStatusNameTakenError
from app.task.core.ports.api.commands.create_task_status_command import CreateTaskStatusCommand
from app.task.core.ports.api.create_task_status_port import CreateTaskStatusPort
from app.task.core.ports.spi.db.repositories.task_status_port import TaskStatusPort


class CreateTaskStatusUseCase(CreateTaskStatusPort):
    def __init__(
        self,
        organization_repository: OrganizationPort,
        status_repository: TaskStatusPort,
        authorizer: Authorizer,
    ) -> None:
        self._organization_repository = organization_repository
        self._status_repository = status_repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.CREATE_TASK_STATUS)
    def execute(self, actor: Actor, command: CreateTaskStatusCommand) -> TaskStatus:
        if self._organization_repository.get_by_id(command.organization_id) is None:
            raise OrganizationNotFoundError(command.organization_id)

        existing = self._status_repository.get_all_for_organization(command.organization_id)
        has_default = any(status.is_default for status in existing)
        status = TaskStatus(
            id=None,
            organization_id=command.organization_id,
            category=command.category,
            name=command.name,
            color=Color(command.color),
            position=Position(max((status.position.value for status in existing), default=-1) + 1),
            is_default=command.is_default or (not has_default and command.category is StatusCategory.TODO),
        )
        if any(other.name == status.name for other in existing):
            raise TaskStatusNameTakenError(status.name)
        return self._status_repository.create_obj(status)
