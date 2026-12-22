from typing import Protocol

from app.annotation.core.domain.attachment_download import AttachmentDownload
from app.annotation.core.ports.api.queries.download_attachment_query import DownloadAttachmentQuery
from app.shared.core.ports.api.actor import Actor


class DownloadAttachmentPort(Protocol):
    def execute(self, actor: Actor, query: DownloadAttachmentQuery) -> AttachmentDownload: ...
