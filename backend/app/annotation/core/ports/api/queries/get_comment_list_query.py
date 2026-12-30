from dataclasses import dataclass

from app.shared.core.domain.constants import PAGE_OFFSET_MIN, PAGE_SIZE_DEFAULT


@dataclass(frozen=True, slots=True)
class GetCommentListQuery:
    organization_id: int
    task_id: int | None = None
    project_id: int | None = None
    limit: int = PAGE_SIZE_DEFAULT
    offset: int = PAGE_OFFSET_MIN
