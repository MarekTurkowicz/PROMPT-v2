from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CreateCommentCommand:
    organization_id: int
    content: str
    task_id: int | None = None
    project_id: int | None = None
    parent_id: int | None = None
