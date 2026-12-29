from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class AcceptInvitationCommand:
    organization_id: int
