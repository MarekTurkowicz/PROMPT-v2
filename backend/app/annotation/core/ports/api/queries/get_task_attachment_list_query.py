from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class GetTaskAttachmentListQuery:
    organization_id: int
    task_id: int
