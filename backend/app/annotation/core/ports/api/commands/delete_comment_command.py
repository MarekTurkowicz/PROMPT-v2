from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class DeleteCommentCommand:
    organization_id: int
    comment_id: int
