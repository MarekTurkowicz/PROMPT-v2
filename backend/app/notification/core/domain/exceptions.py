from app.shared.core.domain.error_kind import ErrorKind
from app.shared.core.domain.exceptions import DomainError


class NotOrganizationMemberError(DomainError):
    kind = ErrorKind.FORBIDDEN
    code = "notification.not_organization_member"

    def __init__(self, user_id: int, organization_id: int) -> None:
        super().__init__(
            f"User {user_id} is not a member of organization {organization_id}.",
            organization_id=organization_id,
        )


class NotificationNotFoundError(DomainError):
    kind = ErrorKind.NOT_FOUND
    code = "notification.not_found"

    def __init__(self, notification_id: int) -> None:
        super().__init__(f"Notification {notification_id} does not exist.", notification_id=notification_id)
