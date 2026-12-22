from dataclasses import dataclass

from app.finance.core.domain.enums.task_template_skip_reason import TaskTemplateSkipReason


@dataclass(frozen=True, slots=True)
class SkippedTaskTemplate:
    task_template_id: int
    reason: TaskTemplateSkipReason


@dataclass(frozen=True, slots=True)
class UpdateTaskTemplatesResult:
    updated_task_template_ids: tuple[int, ...]
    skipped: tuple[SkippedTaskTemplate, ...]


@dataclass(frozen=True, slots=True)
class DeleteTaskTemplatesResult:
    deleted_task_template_ids: tuple[int, ...]
    skipped: tuple[SkippedTaskTemplate, ...]
