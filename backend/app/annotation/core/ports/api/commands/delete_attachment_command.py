from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class DeleteAttachmentCommand:
    organization_id: int
    attachment_id: int
