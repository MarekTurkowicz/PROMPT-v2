from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class UpdateCommentCommand:
    organization_id: int
    comment_id: int
    content: str
