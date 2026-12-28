from datetime import datetime

from app.activity.core.domain.entities.activity_log import ActivityLog
from app.activity.core.ports.api.delete_old_activity_logs_port import DeleteOldActivityLogsPort
from app.activity.core.ports.spi.db.repositories.activity_log_port import ActivityLogPort
from app.organization.core.ports.spi.db.repositories.organization_port import OrganizationPort


class DeleteOldActivityLogsUseCase(DeleteOldActivityLogsPort):
    def __init__(
        self, activity_log_repository: ActivityLogPort, organization_repository: OrganizationPort
    ) -> None:
        self._activity_log_repository = activity_log_repository
        self._organization_repository = organization_repository

    def delete_expired(self, now: datetime) -> int:
        deleted = 0
        for organization in self._organization_repository.get_all():
            assert organization.id is not None
            cutoff = ActivityLog.deletable_before(now, organization.settings.activity_retention_months)
            deleted += self._activity_log_repository.delete_older_than(organization.id, cutoff)
        return deleted
