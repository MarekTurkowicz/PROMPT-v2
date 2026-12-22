from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.access.core.domain.exceptions import InactiveMembershipError
from app.organization.core.domain.enums.member_status import MemberStatus
from app.organization.core.ports.spi.db.repositories.organization_member_port import OrganizationMemberPort
from app.project.core.domain.entities.project import Project
from app.project.core.domain.enums.status_category import StatusCategory
from app.project.core.domain.exceptions import ProjectReadOnlyError
from app.project.core.ports.spi.db.repositories.project_port import ProjectPort
from app.shared.core.ports.api.actor import Actor
from app.task.core.application.task_lookup import (
    check_parent_project,
    get_organization_project,
    get_selectable_status,
)
from app.task.core.domain.entities.task import Task
from app.task.core.domain.entities.task_status import TaskStatus
from app.task.core.domain.value_objects.estimated_hours import EstimatedHours
from app.task.core.domain.value_objects.priority import Priority
from app.task.core.ports.api.commands.create_task_command import CreateTaskCommand
from app.task.core.ports.api.create_task_port import CreateTaskPort
from app.task.core.ports.spi.db.repositories.task_port import TaskPort
from app.task.core.ports.spi.db.repositories.task_status_port import TaskStatusPort


class CreateTaskUseCase(CreateTaskPort):
    def __init__(
        self,
        task_repository: TaskPort,
        status_repository: TaskStatusPort,
        project_repository: ProjectPort,
        member_repository: OrganizationMemberPort,
        authorizer: Authorizer,
    ) -> None:
        self._task_repository = task_repository
        self._status_repository = status_repository
        self._project_repository = project_repository
        self._member_repository = member_repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.CREATE_TASK)
    def execute(self, actor: Actor, command: CreateTaskCommand) -> Task:
        project = get_organization_project(
            self._project_repository, command.organization_id, command.project_id
        )
        if project.status.is_read_only:
            raise ProjectReadOnlyError(command.project_id)

        # A superuser passes the permission check without being a member, but the author must be one.
        author = self._member_repository.get_member_by_user_id(command.organization_id, actor.user_id)
        if author is None or author.status is not MemberStatus.ACTIVE:
            raise InactiveMembershipError(actor.user_id, command.organization_id)

        task = Task(
            id=None,
            project_id=command.project_id,
            status_id=None,
            status_category=StatusCategory.TODO,
            title=command.title,
            description=command.description,
            priority=Priority(command.priority),
            parent_id=command.parent_id,
            start_date=command.start_date,
            due_date=command.due_date,
            est_hours=None if command.est_hours is None else EstimatedHours(command.est_hours),
            created_by_id=author.id,
        )
        if command.parent_id is not None:
            check_parent_project(self._task_repository, command.parent_id, command.project_id)

        status = self._find_status(project, command.status_id)
        return self._task_repository.create_obj(task if status is None else task.with_status(status))

    def _find_status(self, project: Project, status_id: int | None) -> TaskStatus | None:
        if status_id is not None:
            return get_selectable_status(self._status_repository, project, status_id)
        statuses = self._status_repository.get_all_for_organization(project.organization_id)
        return next((status for status in statuses if status.is_default), None)
