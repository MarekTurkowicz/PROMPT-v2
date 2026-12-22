from app.shared.core.domain.error_kind import ErrorKind
from app.shared.core.domain.exceptions import DomainError, InvalidValueError


class InvalidCommentContentError(InvalidValueError):
    code = "annotation.invalid_comment_content"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("comment content", value, msg)


class InvalidCommentTargetError(InvalidValueError):
    code = "annotation.invalid_comment_target"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("comment target", value, msg)


class InvalidParentCommentError(InvalidValueError):
    code = "annotation.invalid_parent_comment"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("parent comment", value, msg)


class InvalidFileSizeError(InvalidValueError):
    code = "annotation.invalid_file_size"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("file size", value, msg)


class CommentAuthorNotMemberError(DomainError):
    kind = ErrorKind.FORBIDDEN
    code = "annotation.comment_author_not_member"

    def __init__(self, user_id: int, organization_id: int) -> None:
        super().__init__(
            f"User {user_id} is not an active member of organization {organization_id}.",
            organization_id=organization_id,
        )
