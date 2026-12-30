from typing import Any

from django.core.exceptions import ImproperlyConfigured

from app.access.adapter.outbound.relational_db.repositories.group_access_repository import (
    GroupAccessRepository,
)
from app.access.adapter.outbound.relational_db.repositories.organization_access_repository import (
    OrganizationAccessRepository,
)
from app.access.adapter.outbound.relational_db.repositories.user_repository import (
    UserRepository,
)
from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import get_required_permission
from app.access.core.application.without_permission import get_no_permission_reason
from app.access.core.ports.spi.db.repositories.group_access_port import GroupAccessPort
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
from app.annotation.adapter.outbound.file_storage.django_file_storage import DjangoFileStorage
from app.annotation.adapter.outbound.relational_db.repositories.attachment_repository import (
    AttachmentRepository,
)
from app.annotation.adapter.outbound.relational_db.repositories.comment_repository import (
    CommentRepository,
)
from app.annotation.core.application.attachment_uploader import AttachmentUploader
from app.annotation.core.application.comment_target_checker import CommentTargetChecker
from app.annotation.core.application.create_comment_attachment_use_case import CreateCommentAttachmentUseCase
from app.annotation.core.application.create_comment_use_case import CreateCommentUseCase
from app.annotation.core.application.create_task_attachment_use_case import CreateTaskAttachmentUseCase
from app.annotation.core.application.delete_attachment_use_case import DeleteAttachmentUseCase
from app.annotation.core.application.delete_comment_use_case import DeleteCommentUseCase
from app.annotation.core.application.download_attachment_use_case import DownloadAttachmentUseCase
from app.annotation.core.application.get_comment_list_use_case import GetCommentListUseCase
from app.annotation.core.application.get_task_attachment_list_use_case import GetTaskAttachmentListUseCase
from app.annotation.core.application.update_comment_use_case import UpdateCommentUseCase
from app.annotation.core.ports.api.create_comment_attachment_port import CreateCommentAttachmentPort
from app.annotation.core.ports.api.create_comment_port import CreateCommentPort
from app.annotation.core.ports.api.create_task_attachment_port import CreateTaskAttachmentPort
from app.annotation.core.ports.api.delete_attachment_port import DeleteAttachmentPort
from app.annotation.core.ports.api.delete_comment_port import DeleteCommentPort
from app.annotation.core.ports.api.download_attachment_port import DownloadAttachmentPort
from app.annotation.core.ports.api.get_comment_list_port import GetCommentListPort
from app.annotation.core.ports.api.get_task_attachment_list_port import GetTaskAttachmentListPort
from app.annotation.core.ports.api.update_comment_port import UpdateCommentPort
from app.annotation.core.ports.spi.db.repositories.attachment_port import AttachmentPort
from app.annotation.core.ports.spi.db.repositories.comment_port import CommentPort
from app.annotation.core.ports.spi.storage.file_storage_port import FileStoragePort
from app.finance.adapter.outbound.relational_db.repositories.funding_repository import (
    FundingRepository,
)
from app.finance.core.application.create_funding_use_case import CreateFundingUseCase
from app.finance.core.application.create_task_template_use_case import (
    CreateTaskTemplateUseCase,
)
from app.finance.core.application.delete_fundings_use_case import DeleteFundingsUseCase
from app.finance.core.application.delete_task_templates_use_case import (
    DeleteTaskTemplatesUseCase,
)
from app.finance.core.application.get_funding_use_case import GetFundingUseCase
from app.finance.core.application.get_organization_funding_list_use_case import (
    GetOrganizationFundingListUseCase,
)
from app.finance.core.application.get_task_template_list_use_case import (
    GetTaskTemplateListUseCase,
)
from app.finance.core.application.update_funding_use_case import UpdateFundingUseCase
from app.finance.core.application.update_fundings_use_case import UpdateFundingsUseCase
from app.finance.core.application.update_task_template_use_case import UpdateTaskTemplateUseCase
from app.finance.core.application.update_task_templates_use_case import UpdateTaskTemplatesUseCase
from app.finance.core.ports.api.create_funding_port import CreateFundingPort
from app.finance.core.ports.api.create_task_template_port import CreateTaskTemplatePort
from app.finance.core.ports.api.delete_fundings_port import DeleteFundingsPort
from app.finance.core.ports.api.delete_task_templates_port import DeleteTaskTemplatesPort
from app.finance.core.ports.api.get_funding_port import GetFundingPort
from app.finance.core.ports.api.get_organization_funding_list_port import (
    GetOrganizationFundingListPort,
)
from app.finance.core.ports.api.get_task_template_list_port import GetTaskTemplateListPort
from app.finance.core.ports.api.update_funding_port import UpdateFundingPort
from app.finance.core.ports.api.update_fundings_port import UpdateFundingsPort
from app.finance.core.ports.api.update_task_template_port import UpdateTaskTemplatePort
from app.finance.core.ports.api.update_task_templates_port import UpdateTaskTemplatesPort
from app.finance.core.ports.spi.db.repositories.funding_port import FundingPort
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
from app.organization.adapter.outbound.relational_db.repositories.member_group_repository import (
    MemberGroupRepository,
)
from app.organization.adapter.outbound.relational_db.repositories.organization_member_repository import (
    OrganizationMemberRepository,
)
from app.organization.adapter.outbound.relational_db.repositories.organization_repository import (
    OrganizationRepository,
)
from app.organization.core.application.add_members_to_group_use_case import (
    AddMembersToGroupUseCase,
)
from app.organization.core.application.add_organization_member_use_case import (
    AddOrganizationMemberUseCase,
)
from app.organization.core.application.create_group_use_case import CreateGroupUseCase
from app.organization.core.application.create_organization_use_case import (
    CreateOrganizationUseCase,
)
from app.organization.core.application.delete_group_use_case import DeleteGroupUseCase
from app.organization.core.application.get_group_list_use_case import GetGroupListUseCase
from app.organization.core.application.get_organization_member_list_use_case import (
    GetOrganizationMemberListUseCase,
)
from app.organization.core.application.get_organization_member_use_case import (
    GetOrganizationMemberUseCase,
)
from app.organization.core.application.get_organization_use_case import GetOrganizationUseCase
from app.organization.core.application.get_own_member_profile_use_case import GetOwnMemberProfileUseCase
from app.organization.core.application.remove_members_from_group_use_case import (
    RemoveMembersFromGroupUseCase,
)
from app.organization.core.application.update_group_use_case import UpdateGroupUseCase
from app.organization.core.application.update_member_profile_use_case import (
    UpdateMemberProfileUseCase,
)
from app.organization.core.application.update_organization_settings_use_case import (
    UpdateOrganizationSettingsUseCase,
)
from app.organization.core.application.update_organization_use_case import (
    UpdateOrganizationUseCase,
)
from app.organization.core.application.update_own_member_profile_use_case import (
    UpdateOwnMemberProfileUseCase,
)
from app.organization.core.ports.api.add_members_to_group_port import AddMembersToGroupPort
from app.organization.core.ports.api.add_organization_member_port import (
    AddOrganizationMemberPort,
)
from app.organization.core.ports.api.create_group_port import CreateGroupPort
from app.organization.core.ports.api.create_organization_port import (
    CreateOrganizationPort,
)
from app.organization.core.ports.api.delete_group_port import DeleteGroupPort
from app.organization.core.ports.api.get_group_list_port import GetGroupListPort
from app.organization.core.ports.api.get_organization_member_list_port import (
    GetOrganizationMemberListPort,
)
from app.organization.core.ports.api.get_organization_member_port import GetOrganizationMemberPort
from app.organization.core.ports.api.get_organization_port import GetOrganizationPort
from app.organization.core.ports.api.get_own_member_profile_port import GetOwnMemberProfilePort
from app.organization.core.ports.api.remove_members_from_group_port import (
    RemoveMembersFromGroupPort,
)
from app.organization.core.ports.api.update_group_port import UpdateGroupPort
from app.organization.core.ports.api.update_member_profile_port import UpdateMemberProfilePort
from app.organization.core.ports.api.update_organization_port import UpdateOrganizationPort
from app.organization.core.ports.api.update_organization_settings_port import (
    UpdateOrganizationSettingsPort,
)
from app.organization.core.ports.api.update_own_member_profile_port import (
    UpdateOwnMemberProfilePort,
)
from app.organization.core.ports.spi.db.repositories.member_group_port import MemberGroupPort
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
    FundingPort: FundingRepository,
    AttachmentPort: AttachmentRepository,
    MemberGroupPort: MemberGroupRepository,
    GroupAccessPort: GroupAccessRepository,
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
    get_organization_member: GetOrganizationMemberPort
    update_member_profile: UpdateMemberProfilePort
    update_own_member_profile: UpdateOwnMemberProfilePort
    get_own_member_profile: GetOwnMemberProfilePort
    get_comment_list: GetCommentListPort
    create_comment: CreateCommentPort
    update_comment: UpdateCommentPort
    delete_comment: DeleteCommentPort
    get_organization_funding_list: GetOrganizationFundingListPort
    create_funding: CreateFundingPort
    get_task_attachment_list: GetTaskAttachmentListPort
    create_task_attachment: CreateTaskAttachmentPort
    create_comment_attachment: CreateCommentAttachmentPort
    download_attachment: DownloadAttachmentPort
    delete_attachment: DeleteAttachmentPort
    file_storage: FileStoragePort
    get_funding: GetFundingPort
    update_funding: UpdateFundingPort
    update_fundings: UpdateFundingsPort
    delete_fundings: DeleteFundingsPort
    get_task_template_list: GetTaskTemplateListPort
    create_task_template: CreateTaskTemplatePort
    update_task_template: UpdateTaskTemplatePort
    update_task_templates: UpdateTaskTemplatesPort
    delete_task_templates: DeleteTaskTemplatesPort
    get_group_list: GetGroupListPort
    create_group: CreateGroupPort
    update_group: UpdateGroupPort
    delete_group: DeleteGroupPort
    add_members_to_group: AddMembersToGroupPort
    remove_members_from_group: RemoveMembersFromGroupPort
    get_organization: GetOrganizationPort
    update_organization: UpdateOrganizationPort
    repositories: dict[type, Any]

    def __init__(self) -> None:
        self._create_repositories()
        self.file_storage = DjangoFileStorage()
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
        self.get_organization_member = GetOrganizationMemberUseCase(
            member_repository=self.repositories[OrganizationMemberPort],
            authorizer=self.authorizer,
        )
        self.update_member_profile = UpdateMemberProfileUseCase(
            member_repository=self.repositories[OrganizationMemberPort],
            authorizer=self.authorizer,
        )
        self.update_own_member_profile = UpdateOwnMemberProfileUseCase(
            member_repository=self.repositories[OrganizationMemberPort],
            authorizer=self.authorizer,
        )
        self.get_own_member_profile = GetOwnMemberProfileUseCase(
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
            attachment_repository=self.repositories[AttachmentPort],
            member_repository=self.repositories[OrganizationMemberPort],
            file_storage=self.file_storage,
            authorizer=self.authorizer,
        )
        self.get_organization_funding_list = GetOrganizationFundingListUseCase(
            organization_repository=self.repositories[OrganizationPort],
            funding_repository=self.repositories[FundingPort],
            authorizer=self.authorizer,
        )
        self.create_funding = CreateFundingUseCase(
            organization_repository=self.repositories[OrganizationPort],
            funding_repository=self.repositories[FundingPort],
            authorizer=self.authorizer,
        )
        self.get_task_attachment_list = GetTaskAttachmentListUseCase(
            attachment_repository=self.repositories[AttachmentPort],
            task_repository=self.repositories[TaskPort],
            authorizer=self.authorizer,
        )
        attachment_uploader = AttachmentUploader(
            attachment_repository=self.repositories[AttachmentPort],
            file_storage=self.file_storage,
        )
        self.create_task_attachment = CreateTaskAttachmentUseCase(
            task_repository=self.repositories[TaskPort],
            member_repository=self.repositories[OrganizationMemberPort],
            uploader=attachment_uploader,
            authorizer=self.authorizer,
        )
        self.create_comment_attachment = CreateCommentAttachmentUseCase(
            comment_repository=self.repositories[CommentPort],
            member_repository=self.repositories[OrganizationMemberPort],
            uploader=attachment_uploader,
            authorizer=self.authorizer,
        )
        self.download_attachment = DownloadAttachmentUseCase(
            attachment_repository=self.repositories[AttachmentPort],
            file_storage=self.file_storage,
            authorizer=self.authorizer,
        )
        self.delete_attachment = DeleteAttachmentUseCase(
            attachment_repository=self.repositories[AttachmentPort],
            member_repository=self.repositories[OrganizationMemberPort],
            file_storage=self.file_storage,
            authorizer=self.authorizer,
        )
        self.get_funding = GetFundingUseCase(
            funding_repository=self.repositories[FundingPort],
            authorizer=self.authorizer,
        )
        self.update_funding = UpdateFundingUseCase(
            funding_repository=self.repositories[FundingPort],
            authorizer=self.authorizer,
        )
        self.update_fundings = UpdateFundingsUseCase(
            funding_repository=self.repositories[FundingPort],
            authorizer=self.authorizer,
        )
        self.delete_fundings = DeleteFundingsUseCase(
            funding_repository=self.repositories[FundingPort],
            authorizer=self.authorizer,
        )
        self.get_task_template_list = GetTaskTemplateListUseCase(
            funding_repository=self.repositories[FundingPort],
            authorizer=self.authorizer,
        )
        self.create_task_template = CreateTaskTemplateUseCase(
            funding_repository=self.repositories[FundingPort],
            authorizer=self.authorizer,
        )
        self.update_task_template = UpdateTaskTemplateUseCase(
            funding_repository=self.repositories[FundingPort],
            authorizer=self.authorizer,
        )
        self.update_task_templates = UpdateTaskTemplatesUseCase(
            funding_repository=self.repositories[FundingPort],
            authorizer=self.authorizer,
        )
        self.delete_task_templates = DeleteTaskTemplatesUseCase(
            funding_repository=self.repositories[FundingPort],
            authorizer=self.authorizer,
        )
        self.get_group_list = GetGroupListUseCase(
            organization_repository=self.repositories[OrganizationPort],
            group_repository=self.repositories[MemberGroupPort],
            authorizer=self.authorizer,
        )
        self.create_group = CreateGroupUseCase(
            organization_repository=self.repositories[OrganizationPort],
            group_repository=self.repositories[MemberGroupPort],
            authorizer=self.authorizer,
        )
        self.update_group = UpdateGroupUseCase(
            group_repository=self.repositories[MemberGroupPort],
            group_access=self.repositories[GroupAccessPort],
            authorizer=self.authorizer,
        )
        self.delete_group = DeleteGroupUseCase(
            group_repository=self.repositories[MemberGroupPort],
            authorizer=self.authorizer,
        )
        self.add_members_to_group = AddMembersToGroupUseCase(
            group_repository=self.repositories[MemberGroupPort],
            member_repository=self.repositories[OrganizationMemberPort],
            group_access=self.repositories[GroupAccessPort],
            authorizer=self.authorizer,
        )
        self.remove_members_from_group = RemoveMembersFromGroupUseCase(
            group_repository=self.repositories[MemberGroupPort],
            authorizer=self.authorizer,
        )
        self.get_organization = GetOrganizationUseCase(
            repository=self.repositories[OrganizationPort],
            authorizer=self.authorizer,
        )
        self.update_organization = UpdateOrganizationUseCase(
            repository=self.repositories[OrganizationPort],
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
