from dataclasses import dataclass, replace
from datetime import datetime

from app.organization.core.domain.constants import (
    MEMBER_AVATAR_URL_MAX_LENGTH,
    MEMBER_EMAIL_MAX_LENGTH,
    MEMBER_JOB_TITLE_MAX_LENGTH,
    MEMBER_PHONE_MAX_LENGTH,
)
from app.organization.core.domain.enums.member_status import MemberStatus
from app.organization.core.domain.exceptions import (
    InvalidMemberProfileError,
    InvitationNotPendingError,
)


@dataclass(frozen=True, slots=True)
class OrganizationMember:
    id: int | None
    user_id: int
    organization_id: int
    status: MemberStatus
    email: str | None = None
    phone: str | None = None
    job_title: str | None = None
    avatar_url: str | None = None
    joined_at: datetime | None = None

    def __post_init__(self) -> None:
        for field_name, max_length in (
            ("email", MEMBER_EMAIL_MAX_LENGTH),
            ("phone", MEMBER_PHONE_MAX_LENGTH),
            ("job_title", MEMBER_JOB_TITLE_MAX_LENGTH),
            ("avatar_url", MEMBER_AVATAR_URL_MAX_LENGTH),
        ):
            value = getattr(self, field_name)

            if value is not None and len(value) > max_length:
                raise InvalidMemberProfileError(
                    self,
                    f"{field_name} must be at most {max_length} characters.",
                )

    def accept_invitation(self, accepted_at: datetime) -> OrganizationMember:
        self._require_pending_invitation()
        return replace(self, status=MemberStatus.ACTIVE, joined_at=accepted_at)

    def decline_invitation(self) -> OrganizationMember:
        self._require_pending_invitation()
        return replace(self, status=MemberStatus.LEFT)

    def _require_pending_invitation(self) -> None:
        if self.status is not MemberStatus.INVITED:
            raise InvitationNotPendingError(self.organization_id, self.status)
