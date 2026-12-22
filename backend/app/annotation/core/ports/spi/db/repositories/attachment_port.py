from typing import Protocol

from app.annotation.core.domain.attachment_list import AttachmentListItem
from app.annotation.core.domain.entities.attachment import Attachment


class AttachmentPort(Protocol):
    def get_by_id(self, organization_id: int, attachment_id: int) -> Attachment | None: ...

    def get_list_for_task(self, task_id: int) -> list[AttachmentListItem]: ...

    def get_file_keys_for_thread(self, comment_id: int) -> list[str]:
        """Storage keys of the files attached to the comment and to its replies."""

    def create_obj(self, attachment: Attachment) -> Attachment: ...

    def delete_by_id(self, attachment_id: int) -> None: ...
