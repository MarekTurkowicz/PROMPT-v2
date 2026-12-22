from typing import Protocol

from app.annotation.core.domain.attachment_list import AttachmentListItem
from app.annotation.core.ports.api.queries.get_task_attachment_list_query import GetTaskAttachmentListQuery
from app.shared.core.ports.api.actor import Actor


class GetTaskAttachmentListPort(Protocol):
    def execute(self, actor: Actor, query: GetTaskAttachmentListQuery) -> list[AttachmentListItem]: ...
