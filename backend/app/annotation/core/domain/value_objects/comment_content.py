from dataclasses import dataclass
from typing import ClassVar

from app.annotation.core.domain.constants import COMMENT_CONTENT_MAX_LENGTH, COMMENT_CONTENT_MIN_LENGTH
from app.annotation.core.domain.exceptions import InvalidCommentContentError


@dataclass(frozen=True, slots=True)
class CommentContent:
    MIN_LENGTH: ClassVar[int] = COMMENT_CONTENT_MIN_LENGTH
    MAX_LENGTH: ClassVar[int] = COMMENT_CONTENT_MAX_LENGTH

    value: str

    def __post_init__(self) -> None:
        if len(self.value.strip()) < self.MIN_LENGTH:
            raise InvalidCommentContentError(self.value, "must not be empty")
        if len(self.value) > self.MAX_LENGTH:
            raise InvalidCommentContentError(
                f"{len(self.value)} characters", f"must have at most {self.MAX_LENGTH} characters"
            )
