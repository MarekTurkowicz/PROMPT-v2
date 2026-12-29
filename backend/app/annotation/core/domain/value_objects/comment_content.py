import re
from dataclasses import dataclass
from typing import ClassVar

from app.annotation.core.domain.constants import COMMENT_CONTENT_MAX_LENGTH, COMMENT_CONTENT_MIN_LENGTH
from app.annotation.core.domain.exceptions import InvalidCommentContentError

# Written by the frontend, e.g. "@[member:42]". At most 18 digits, so the id always fits in a bigint.
_MENTION = re.compile(r"@\[member:([0-9]{1,18})\]")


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

    @property
    def mentioned_member_ids(self) -> frozenset[int]:
        return frozenset(int(member_id) for member_id in _MENTION.findall(self.value))
