from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class DownloadAttachmentQuery:
    organization_id: int
    attachment_id: int
