from app.shared.core.domain.error_kind import ErrorKind
from app.shared.core.domain.exceptions import DomainError, InvalidValueError


class InvalidCommentContentError(InvalidValueError):
    code = "annotation.invalid_comment_content"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("comment content", value, msg)


class StoredCommentTooLongError(DomainError):
    kind = ErrorKind.CONFLICT
    code = "annotation.stored_comment_too_long"

    def __init__(self, comment_id: int, length: int, max_length: int) -> None:
        super().__init__(
            f"Comment {comment_id} cannot be read: it has {length} characters "
            f"and the current limit is {max_length}.",
            comment_id=comment_id,
            length=length,
            max_length=max_length,
        )


class InvalidCommentTargetError(InvalidValueError):
    code = "annotation.invalid_comment_target"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("comment target", value, msg)


class InvalidParentCommentError(InvalidValueError):
    code = "annotation.invalid_parent_comment"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("parent comment", value, msg)


class ThreadRepliesLimitReachedError(DomainError):
    kind = ErrorKind.CONFLICT
    code = "annotation.thread_replies_limit_reached"

    def __init__(self, comment_id: int, max_count: int) -> None:
        super().__init__(
            f"The thread of comment {comment_id} already has the maximum of {max_count} replies.",
            comment_id=comment_id,
            max_count=max_count,
        )


class InvalidFileSizeError(InvalidValueError):
    code = "annotation.invalid_file_size"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("file size", value, msg)


class InvalidAttachmentNameError(InvalidValueError):
    code = "annotation.invalid_attachment_name"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("attachment name", value, msg)


class InvalidAttachmentTypeError(InvalidValueError):
    code = "annotation.invalid_attachment_type"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("attachment type", value, msg)


class InvalidAttachmentTargetError(InvalidValueError):
    code = "annotation.invalid_attachment_target"

    def __init__(self, value: object, msg: str) -> None:
        super().__init__("attachment target", value, msg)


class AttachmentNotFoundError(DomainError):
    kind = ErrorKind.NOT_FOUND
    code = "annotation.attachment_not_found"

    def __init__(self, attachment_id: int) -> None:
        super().__init__(f"Attachment {attachment_id} does not exist.", attachment_id=attachment_id)


class StoredFileNotFoundError(DomainError):
    kind = ErrorKind.NOT_FOUND
    code = "annotation.stored_file_not_found"

    def __init__(self, key: str) -> None:
        super().__init__(f"The stored file {key} does not exist.")


class CommentNotFoundError(DomainError):
    kind = ErrorKind.NOT_FOUND
    code = "annotation.comment_not_found"

    def __init__(self, comment_id: int) -> None:
        super().__init__(f"Comment {comment_id} does not exist.", comment_id=comment_id)


class NotCommentAuthorError(DomainError):
    kind = ErrorKind.FORBIDDEN
    code = "annotation.not_comment_author"

    def __init__(self, comment_id: int) -> None:
        super().__init__(f"Only the author can edit comment {comment_id}.", comment_id=comment_id)


class NotActiveMemberError(DomainError):
    kind = ErrorKind.FORBIDDEN
    code = "annotation.not_active_member"

    def __init__(self, user_id: int, organization_id: int) -> None:
        super().__init__(
            f"User {user_id} is not an active member of organization {organization_id}.",
            organization_id=organization_id,
        )
