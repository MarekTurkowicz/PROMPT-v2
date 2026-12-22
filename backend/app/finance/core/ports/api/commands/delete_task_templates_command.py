from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class DeleteTaskTemplatesCommand:
    organization_id: int
    funding_id: int
    task_template_ids: tuple[int, ...]
