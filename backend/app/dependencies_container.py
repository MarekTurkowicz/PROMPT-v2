from typing import Any

from django.core.exceptions import ImproperlyConfigured

from app.access.adapter.outbound.relational_db.repositories.organization_access_repository import (
    OrganizationAccessRepository,
)
from app.access.adapter.outbound.relational_db.repositories.user_repository import (
    UserRepository,
)
from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import get_required_permission
from app.access.core.ports.spi.db.repositories.organization_access_port import (
    OrganizationAccessPort,
)
from app.access.core.ports.user_port import UserPort
from app.activity.adapter.outbound.relational_db.repositories.activity_log_repository import (
    ActivityLogRepository,
)
from app.activity.core.application.delete_old_activity_logs_use_case import (
    DeleteOldActivityLogsUseCase,
)
from app.activity.core.application.get_activity_list_use_case import (
    GetActivityListUseCase,
)
from app.activity.core.ports.api.delete_old_activity_logs_port import (
    DeleteOldActivityLogsPort,
)
from app.activity.core.ports.api.get_activity_list_port import GetActivityListPort
from app.activity.core.ports.spi.db.repositories.activity_log_port import (
    ActivityLogPort,
)
from app.notification.adapter.outbound.relational_db.repositories.notification_repository import (
    NotificationRepository,
)
from app.notification.core.application.create_notification_use_case import CreateNotificationUseCase
from app.notification.core.application.get_notification_list_use_case import (
    GetNotificationListUseCase,
)
from app.notification.core.application.get_unseen_notification_count_use_case import (
    GetUnseenNotificationCountUseCase,
)
from app.notification.core.application.mark_all_notifications_as_read_use_case import (
    MarkAllNotificationsAsReadUseCase,
)
from app.notification.core.application.mark_all_notifications_as_seen_use_case import (
    MarkAllNotificationsAsSeenUseCase,
)
from app.notification.core.application.mark_all_notifications_as_unseen_use_case import (
    MarkAllNotificationsAsUnseenUseCase,
)
from app.notification.core.application.mark_notification_as_read_use_case import MarkNotificationAsReadUseCase
from app.notification.core.application.mark_notification_as_unread_use_case import (
    MarkNotificationAsUnreadUseCase,
)
from app.notification.core.ports.api.create_notification_port import CreateNotificationPort
from app.notification.core.ports.api.get_notification_list_port import GetNotificationListPort
from app.notification.core.ports.api.get_unseen_notification_count_port import (
    GetUnseenNotificationCountPort,
)
from app.notification.core.ports.api.mark_all_notifications_as_read_port import MarkAllNotificationsAsReadPort
from app.notification.core.ports.api.mark_all_notifications_as_seen_port import MarkAllNotificationsAsSeenPort
from app.notification.core.ports.api.mark_all_notifications_as_unseen_port import (
    MarkAllNotificationsAsUnseenPort,
)
from app.notification.core.ports.api.mark_notification_as_read_port import MarkNotificationAsReadPort
from app.notification.core.ports.api.mark_notification_as_unread_port import MarkNotificationAsUnreadPort
from app.notification.core.ports.spi.db.repositories.notification_port import (
    NotificationPort,
)
from app.organization.adapter.outbound.relational_db.repositories.organization_member_repository import (
    OrganizationMemberRepository,
)
from app.organization.adapter.outbound.relational_db.repositories.organization_repository import (
    OrganizationRepository,
)
from app.organization.core.application.add_organization_member_use_case import (
    AddOrganizationMemberUseCase,
)
from app.organization.core.application.create_organization_use_case import (
    CreateOrganizationUseCase,
)
from app.organization.core.application.update_organization_settings_use_case import (
    UpdateOrganizationSettingsUseCase,
)
from app.organization.core.ports.api.add_organization_member_port import (
    AddOrganizationMemberPort,
)
from app.organization.core.ports.api.create_organization_port import (
    CreateOrganizationPort,
)
from app.organization.core.ports.api.update_organization_settings_port import (
    UpdateOrganizationSettingsPort,
)
from app.organization.core.ports.spi.db.repositories.organization_member_port import (
    OrganizationMemberPort,
)
from app.organization.core.ports.spi.db.repositories.organization_port import (
    OrganizationPort,
)
from app.project.adapter.outbound.relational_db.repositories.project_repository import (
    ProjectRepository,
)
from app.project.core.application.create_project_use_case import CreateProjectUseCase
from app.project.core.application.get_organization_project_list_use_case import (
    GetOrganizationProjectListUseCase,
)
from app.project.core.ports.api.create_project_port import CreateProjectPort
from app.project.core.ports.api.get_organization_project_list_port import (
    GetOrganizationProjectListPort,
)
from app.project.core.ports.spi.db.repositories.project_port import ProjectPort
from app.task.adapter.outbound.relational_db.repositories.task_repository import (
    TaskRepository,
)
from app.task.core.application.get_organization_task_list_use_case import (
    GetOrganizationTaskGetUseCase,
)
from app.task.core.ports.api.get_organization_task_list_port import (
    GetOrganizationTaskListPort,
)
from app.task.core.ports.spi.db.repositories.task_port import TaskPort

RELATIONAL_DB_REPOSITORIES: dict[type, type] = {
    OrganizationPort: OrganizationRepository,
    OrganizationMemberPort: OrganizationMemberRepository,
    UserPort: UserRepository,
    NotificationPort: NotificationRepository,
    OrganizationAccessPort: OrganizationAccessRepository,
    TaskPort: TaskRepository,
    ActivityLogPort: ActivityLogRepository,
    ProjectPort: ProjectRepository,
}

# create_notification is called by other use cases after their own permission check;
# the inbox use cases work only on the logged-in member's own notifications.
USE_CASES_WITHOUT_PERMISSION = frozenset(
    {
        "create_notification",
        "get_notification_list",
        "get_unseen_notification_count",
        "mark_all_notifications_as_seen",
        "mark_all_notifications_as_unseen",
        "mark_notification_as_read",
        "mark_notification_as_unread",
        "mark_all_notifications_as_read",
    }
)


# TODO Na szybko miałem problem żeby typowanie ogarnąć więc do przekminki
class DependenciesContainer:
    authorizer: Authorizer
    create_notification: CreateNotificationPort
    get_notification_list: GetNotificationListPort
    get_unseen_notification_count: GetUnseenNotificationCountPort
    mark_all_notifications_as_read: MarkAllNotificationsAsReadPort
    mark_notification_as_unread: MarkNotificationAsUnreadPort
    mark_notification_as_read: MarkNotificationAsReadPort
    mark_all_notifications_as_unseen: MarkAllNotificationsAsUnseenPort
    mark_all_notifications_as_seen: MarkAllNotificationsAsSeenPort
    create_organization: CreateOrganizationPort
    update_organization_settings: UpdateOrganizationSettingsPort
    add_organization_member: AddOrganizationMemberPort
    get_organization_task_list: GetOrganizationTaskListPort
    get_activity_list: GetActivityListPort
    delete_old_activity_logs: DeleteOldActivityLogsPort
    get_organization_project_list: GetOrganizationProjectListPort
    create_project: CreateProjectPort
    repositories: dict[type, Any]

    def __init__(self) -> None:
        self._create_repositories()
        self._build()
        self._verify_authorization()

    def _create_repositories(self) -> None:
        self.repositories = {port: repository() for port, repository in RELATIONAL_DB_REPOSITORIES.items()}

    def _build(self) -> None:
        self.authorizer = Authorizer(access_repository=self.repositories[OrganizationAccessPort])
        self.create_notification = CreateNotificationUseCase(
            notification_repository=self.repositories[NotificationPort],
        )
        self.create_organization = CreateOrganizationUseCase(
            repository=self.repositories[OrganizationPort],
            authorizer=self.authorizer,
        )
        self.update_organization_settings = UpdateOrganizationSettingsUseCase(
            repository=self.repositories[OrganizationPort],
            authorizer=self.authorizer,
        )
        self.add_organization_member = AddOrganizationMemberUseCase(
            organization_repository=self.repositories[OrganizationPort],
            member_repository=self.repositories[OrganizationMemberPort],
            user_repository=self.repositories[UserPort],
            activity_log_repository=self.repositories[ActivityLogPort],
            create_notification=self.create_notification,
            authorizer=self.authorizer,
        )
        self.get_organization_task_list = GetOrganizationTaskGetUseCase(
            organization_repository=self.repositories[OrganizationPort],
            task_query_repository=self.repositories[TaskPort],
            authorizer=self.authorizer,
        )
        self.get_notification_list = GetNotificationListUseCase(
            notification_repository=self.repositories[NotificationPort],
            member_repository=self.repositories[OrganizationMemberPort],
        )
        self.get_unseen_notification_count = GetUnseenNotificationCountUseCase(
            notification_repository=self.repositories[NotificationPort],
            member_repository=self.repositories[OrganizationMemberPort],
        )
        self.mark_all_notifications_as_seen = MarkAllNotificationsAsSeenUseCase(
            notification_repository=self.repositories[NotificationPort],
            member_repository=self.repositories[OrganizationMemberPort],
        )
        self.mark_all_notifications_as_unseen = MarkAllNotificationsAsUnseenUseCase(
            notification_repository=self.repositories[NotificationPort],
            member_repository=self.repositories[OrganizationMemberPort],
        )
        self.mark_notification_as_read = MarkNotificationAsReadUseCase(
            notification_repository=self.repositories[NotificationPort],
            member_repository=self.repositories[OrganizationMemberPort],
        )
        self.mark_notification_as_unread = MarkNotificationAsUnreadUseCase(
            notification_repository=self.repositories[NotificationPort],
            member_repository=self.repositories[OrganizationMemberPort],
        )
        self.mark_all_notifications_as_read = MarkAllNotificationsAsReadUseCase(
            notification_repository=self.repositories[NotificationPort],
            member_repository=self.repositories[OrganizationMemberPort],
        )
        self.get_activity_list = GetActivityListUseCase(
            repository=self.repositories[ActivityLogPort],
            authorizer=self.authorizer,
        )
        self.delete_old_activity_logs = DeleteOldActivityLogsUseCase(
            activity_log_repository=self.repositories[ActivityLogPort],
            organization_repository=self.repositories[OrganizationPort],
        )
        self.get_organization_project_list = GetOrganizationProjectListUseCase(
            organization_repository=self.repositories[OrganizationPort],
            project_repository=self.repositories[ProjectPort],
            authorizer=self.authorizer,
        )
        self.create_project = CreateProjectUseCase(
            organization_repository=self.repositories[OrganizationPort],
            member_repository=self.repositories[OrganizationMemberPort],
            project_repository=self.repositories[ProjectPort],
            authorizer=self.authorizer,
        )

    def _verify_authorization(self) -> None:
        for name, dependency in vars(self).items():
            if name in USE_CASES_WITHOUT_PERMISSION:
                continue
            execute = getattr(type(dependency), "execute", None)
            if execute is None:
                continue
            if get_required_permission(execute) is None:
                raise ImproperlyConfigured(
                    f"Use case '{name}' ({type(dependency).__name__}) must decorate execute with "
                    f"@requires_permission."
                )
            if not isinstance(getattr(dependency, "_authorizer", None), Authorizer):
                raise ImproperlyConfigured(
                    f"Use case '{name}' ({type(dependency).__name__}) must keep the Authorizer in "
                    f"self._authorizer."
                )
