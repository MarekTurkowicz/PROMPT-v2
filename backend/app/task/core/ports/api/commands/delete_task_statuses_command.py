from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class DeleteTaskStatusesCommand:
    organization_id: int
    status_ids: tuple[int, ...]
    new_default_status_id: int | None = None
