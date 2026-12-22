from enum import StrEnum


class ProjectStatus(StrEnum):
    PLANNED = "planned"
    ACTIVE = "active"
    CLOSED = "closed"
    CANCELLED = "cancelled"
    ARCHIVED = "archived"

    @property
    def is_read_only(self) -> bool:
        return self in {ProjectStatus.CLOSED, ProjectStatus.CANCELLED, ProjectStatus.ARCHIVED}
