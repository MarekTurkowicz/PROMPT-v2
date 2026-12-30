from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.annotation.core.domain.attachment_list import AttachmentListItem
from app.annotation.core.ports.api.get_task_attachment_list_port import GetTaskAttachmentListPort
from app.annotation.core.ports.api.queries.get_task_attachment_list_query import GetTaskAttachmentListQuery
from app.annotation.core.ports.spi.db.repositories.attachment_port import AttachmentPort
from app.shared.core.ports.api.actor import Actor
from app.task.core.domain.exceptions import TaskNotFoundError
from app.task.core.ports.spi.db.repositories.task_port import TaskPort


class GetTaskAttachmentListUseCase(GetTaskAttachmentListPort):
    def __init__(
        self,
        attachment_repository: AttachmentPort,
        task_repository: TaskPort,
        authorizer: Authorizer,
    ) -> None:
        self._attachment_repository = attachment_repository
        self._task_repository = task_repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.GET_ATTACHMENT_LIST)
    def execute(self, actor: Actor, query: GetTaskAttachmentListQuery) -> list[AttachmentListItem]:
        if not self._task_repository.exists_in_organization(query.task_id, query.organization_id):
            raise TaskNotFoundError(query.task_id)
        return self._attachment_repository.get_list_for_task(query.task_id)
