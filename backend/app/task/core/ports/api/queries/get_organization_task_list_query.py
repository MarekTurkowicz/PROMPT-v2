from dataclasses import dataclass

from app.shared.core.domain.constants import PAGE_OFFSET_MIN, PAGE_SIZE_DEFAULT


@dataclass(frozen=True, slots=True)
class GetOrganizationTaskListQuery:
    organization_id: int
    project_id: int | None = None
    overdue: bool | None = None
    without_status: bool = False
    limit: int = PAGE_SIZE_DEFAULT
    offset: int = PAGE_OFFSET_MIN
