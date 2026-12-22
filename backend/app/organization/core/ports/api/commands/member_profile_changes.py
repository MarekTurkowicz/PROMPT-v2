from dataclasses import dataclass

from app.shared.core.ports.api.unset import UNSET, Unset


@dataclass(frozen=True, slots=True)
class MemberProfileChanges:
    email: str | None | Unset = UNSET
    phone: str | None | Unset = UNSET
    job_title: str | None | Unset = UNSET
    avatar_url: str | None | Unset = UNSET
