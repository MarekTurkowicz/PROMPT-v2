from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class SetUserActiveCommand:
    user_id: int
    is_active: bool
