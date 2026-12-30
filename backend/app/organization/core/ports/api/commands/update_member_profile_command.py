from dataclasses import dataclass

from app.organization.core.ports.api.commands.member_profile_changes import MemberProfileChanges


@dataclass(frozen=True, slots=True)
class UpdateMemberProfileCommand:
    organization_id: int
    member_id: int
    changes: MemberProfileChanges
