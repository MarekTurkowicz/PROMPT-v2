from app.shared.core.domain.error_kind import ErrorKind
from app.shared.core.domain.exceptions import DomainError


class CannotBlockOwnAccountError(DomainError):
    kind = ErrorKind.CONFLICT
    code = "administration.cannot_block_own_account"

    def __init__(self, user_id: int) -> None:
        super().__init__("You cannot block your own account.", user_id=user_id)


class CannotChangeSuperuserError(DomainError):
    kind = ErrorKind.FORBIDDEN
    code = "administration.cannot_change_superuser"

    def __init__(self, user_id: int) -> None:
        super().__init__("Only a superuser can block or unblock a superuser.", user_id=user_id)
