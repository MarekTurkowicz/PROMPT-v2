from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ReorderTaskStatusesCommand:
    organization_id: int
    status_ids: tuple[int, ...]
