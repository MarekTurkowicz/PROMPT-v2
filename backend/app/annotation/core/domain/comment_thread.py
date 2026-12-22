from dataclasses import dataclass

from app.annotation.core.domain.entities.attachment import Attachment
from app.annotation.core.domain.entities.comment import Comment


@dataclass(frozen=True, slots=True)
class CommentWithAuthor:
    comment: Comment
    author_first_name: str
    author_last_name: str
    attachments: tuple[Attachment, ...] = ()


@dataclass(frozen=True, slots=True)
class CommentThread:
    root: CommentWithAuthor
    replies: tuple[CommentWithAuthor, ...] = ()
