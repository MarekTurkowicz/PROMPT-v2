from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class RemoveMembersFromGroupCommand:
    organization_id: int
    group_id: int
    member_ids: tuple[int, ...]
