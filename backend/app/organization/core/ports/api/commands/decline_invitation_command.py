from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class DeclineInvitationCommand:
    organization_id: int
