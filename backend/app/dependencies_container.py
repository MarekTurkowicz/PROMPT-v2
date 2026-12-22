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
from app.access.core.application.without_permission import get_no_permission_reason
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
from app.annotation.adapter.outbound.relational_db.repositories.comment_repository import (
    CommentRepository,
)
from app.annotation.core.application.comment_target_checker import CommentTargetChecker
from app.annotation.core.application.create_comment_use_case import CreateCommentUseCase
from app.annotation.core.application.delete_comment_use_case import DeleteCommentUseCase
from app.annotation.core.application.get_comment_list_use_case import GetCommentListUseCase
from app.annotation.core.application.update_comment_use_case import UpdateCommentUseCase
from app.annotation.core.ports.api.create_comment_port import CreateCommentPort
from app.annotation.core.ports.api.delete_comment_port import DeleteCommentPort
from app.annotation.core.ports.api.get_comment_list_port import GetCommentListPort
from app.annotation.core.ports.api.update_comment_port import UpdateCommentPort
from app.annotation.core.ports.spi.db.repositories.comment_port import CommentPort
from app.notification.adapter.outbound.relational_db.repositories.notification_repository import (
    NotificationRepository,
)
from app.notification.core.application.create_notification_use_case import CreateNotificationUseCase
from app.notification.core.application.get_notification_list_use_case import (
    GetNotificationListUseCase,
)
from app.notification.core.application.get_unread_notification_count_use_case import (
    GetUnreadNotificationCountUseCase,
)
from app.notification.core.application.mark_all_notifications_as_read_use_case import (
    MarkAllNotificationsAsReadUseCase,
)
from app.notification.core.application.mark_notifications_use_case import MarkNotificationsUseCase
from app.notification.core.ports.api.create_notification_port import CreateNotificationPort
from app.notification.core.ports.api.get_notification_list_port import GetNotificationListPort
from app.notification.core.ports.api.get_unread_notification_count_port import (
    GetUnreadNotificationCountPort,
)
from app.notification.core.ports.api.mark_all_notifications_as_read_port import MarkAllNotificationsAsReadPort
from app.notification.core.ports.api.mark_notifications_port import MarkNotificationsPort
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
from app.organization.core.application.get_organization_member_list_use_case import (
    GetOrganizationMemberListUseCase,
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
from app.organization.core.ports.api.get_organization_member_list_port import (
    GetOrganizationMemberListPort,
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
from app.task.adapter.outbound.relational_db.repositories.task_status_repository import TaskStatusRepository
from app.task.core.application.create_task_status_use_case import CreateTaskStatusUseCase
from app.task.core.application.create_task_use_case import CreateTaskUseCase
from app.task.core.application.delete_task_statuses_use_case import DeleteTaskStatusesUseCase
from app.task.core.application.get_organization_task_list_use_case import (
    GetOrganizationTaskGetUseCase,
)
from app.task.core.application.get_task_details_use_case import GetTaskDetailsUseCase
from app.task.core.application.get_task_status_list_use_case import GetTaskStatusListUseCase
from app.task.core.application.reorder_task_statuses_use_case import ReorderTaskStatusesUseCase
from app.task.core.application.update_task_status_use_case import UpdateTaskStatusUseCase
from app.task.core.application.update_task_use_case import UpdateTaskUseCase
from app.task.core.ports.api.create_task_port import CreateTaskPort
from app.task.core.ports.api.create_task_status_port import CreateTaskStatusPort
from app.task.core.ports.api.delete_task_statuses_port import DeleteTaskStatusesPort
from app.task.core.ports.api.get_organization_task_list_port import (
    GetOrganizationTaskListPort,
)
from app.task.core.ports.api.get_task_details_port import GetTaskDetailsPort
from app.task.core.ports.api.get_task_status_list_port import GetTaskStatusListPort
from app.task.core.ports.api.reorder_task_statuses_port import ReorderTaskStatusesPort
from app.task.core.ports.api.update_task_port import UpdateTaskPort
from app.task.core.ports.api.update_task_status_port import UpdateTaskStatusPort
from app.task.core.ports.spi.db.repositories.task_port import TaskPort
from app.task.core.ports.spi.db.repositories.task_status_port import TaskStatusPort

RELATIONAL_DB_REPOSITORIES: dict[type, type] = {
    OrganizationPort: OrganizationRepository,
    OrganizationMemberPort: OrganizationMemberRepository,
    UserPort: UserRepository,
    NotificationPort: NotificationRepository,
    OrganizationAccessPort: OrganizationAccessRepository,
    TaskPort: TaskRepository,
    TaskStatusPort: TaskStatusRepository,
    ActivityLogPort: ActivityLogRepository,
    ProjectPort: ProjectRepository,
    CommentPort: CommentRepository,
}


# TODO Na szybko miałem problem żeby typowanie ogarnąć więc do przekminki
class DependenciesContainer:
    authorizer: Authorizer
    create_notification: CreateNotificationPort
    get_notification_list: GetNotificationListPort
    get_unread_notification_count: GetUnreadNotificationCountPort
    mark_notifications: MarkNotificationsPort
    mark_all_notifications_as_read: MarkAllNotificationsAsReadPort
    create_organization: CreateOrganizationPort
    update_organization_settings: UpdateOrganizationSettingsPort
    add_organization_member: AddOrganizationMemberPort
    get_organization_task_list: GetOrganizationTaskListPort
    create_task: CreateTaskPort
    get_task_details: GetTaskDetailsPort
    update_task: UpdateTaskPort
    get_task_status_list: GetTaskStatusListPort
    create_task_status: CreateTaskStatusPort
    update_task_status: UpdateTaskStatusPort
    reorder_task_statuses: ReorderTaskStatusesPort
    delete_task_statuses: DeleteTaskStatusesPort
    get_activity_list: GetActivityListPort
    delete_old_activity_logs: DeleteOldActivityLogsPort
    get_organization_project_list: GetOrganizationProjectListPort
    create_project: CreateProjectPort
    get_organization_member_list: GetOrganizationMemberListPort
    get_comment_list: GetCommentListPort
    create_comment: CreateCommentPort
    update_comment: UpdateCommentPort
    delete_comment: DeleteCommentPort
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
        self.get_unread_notification_count = GetUnreadNotificationCountUseCase(
            notification_repository=self.repositories[NotificationPort],
            member_repository=self.repositories[OrganizationMemberPort],
        )
        self.mark_notifications = MarkNotificationsUseCase(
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
        self.get_organization_member_list = GetOrganizationMemberListUseCase(
            organization_repository=self.repositories[OrganizationPort],
            member_repository=self.repositories[OrganizationMemberPort],
            authorizer=self.authorizer,
        )

        comment_target_checker = CommentTargetChecker(
            task_repository=self.repositories[TaskPort],
            project_repository=self.repositories[ProjectPort],
        )
        self.get_comment_list = GetCommentListUseCase(
            comment_repository=self.repositories[CommentPort],
            target_checker=comment_target_checker,
            authorizer=self.authorizer,
        )
        self.create_comment = CreateCommentUseCase(
            comment_repository=self.repositories[CommentPort],
            member_repository=self.repositories[OrganizationMemberPort],
            target_checker=comment_target_checker,
            authorizer=self.authorizer,
        )
        self.update_comment = UpdateCommentUseCase(
            comment_repository=self.repositories[CommentPort],
            member_repository=self.repositories[OrganizationMemberPort],
            authorizer=self.authorizer,
        )
        self.delete_comment = DeleteCommentUseCase(
            comment_repository=self.repositories[CommentPort],
            member_repository=self.repositories[OrganizationMemberPort],
            authorizer=self.authorizer,
        )
        self.get_task_status_list = GetTaskStatusListUseCase(
            organization_repository=self.repositories[OrganizationPort],
            status_repository=self.repositories[TaskStatusPort],
            authorizer=self.authorizer,
        )
        self.create_task_status = CreateTaskStatusUseCase(
            organization_repository=self.repositories[OrganizationPort],
            status_repository=self.repositories[TaskStatusPort],
            authorizer=self.authorizer,
        )
        self.update_task_status = UpdateTaskStatusUseCase(
            status_repository=self.repositories[TaskStatusPort],
            authorizer=self.authorizer,
        )
        self.reorder_task_statuses = ReorderTaskStatusesUseCase(
            status_repository=self.repositories[TaskStatusPort],
            authorizer=self.authorizer,
        )
        self.delete_task_statuses = DeleteTaskStatusesUseCase(
            status_repository=self.repositories[TaskStatusPort],
            authorizer=self.authorizer,
        )
        self.create_task = CreateTaskUseCase(
            task_repository=self.repositories[TaskPort],
            status_repository=self.repositories[TaskStatusPort],
            project_repository=self.repositories[ProjectPort],
            member_repository=self.repositories[OrganizationMemberPort],
            authorizer=self.authorizer,
        )
        self.get_task_details = GetTaskDetailsUseCase(
            task_repository=self.repositories[TaskPort],
            project_repository=self.repositories[ProjectPort],
            authorizer=self.authorizer,
        )
        self.update_task = UpdateTaskUseCase(
            task_repository=self.repositories[TaskPort],
            status_repository=self.repositories[TaskStatusPort],
            project_repository=self.repositories[ProjectPort],
            authorizer=self.authorizer,
        )

    def _verify_authorization(self) -> None:
        for name, dependency in vars(self).items():
            execute = getattr(type(dependency), "execute", None)
            if execute is None:
                continue
            if get_no_permission_reason(execute) is not None:
                continue
            if get_required_permission(execute) is None:
                raise ImproperlyConfigured(
                    f"Use case '{name}' ({type(dependency).__name__}) must decorate execute with "
                    f"@requires_permission or @without_permission."
                )
            if not isinstance(getattr(dependency, "_authorizer", None), Authorizer):
                raise ImproperlyConfigured(
                    f"Use case '{name}' ({type(dependency).__name__}) must keep the Authorizer in "
                    f"self._authorizer."
                )
