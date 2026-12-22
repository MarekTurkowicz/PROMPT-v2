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
from app.activity.adapter.outbound.relational_db.repositories.notification_repository import (
    NotificationRepository,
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
from app.activity.core.ports.spi.db.repositories.notification_port import (
    NotificationPort,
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
    CommentPort: CommentRepository,
    AttachmentPort: AttachmentRepository,
}


# TODO Na szybko miałem problem żeby typowanie ogarnąć więc do przekminki
class DependenciesContainer:
    authorizer: Authorizer
    create_organization: CreateOrganizationPort
    update_organization_settings: UpdateOrganizationSettingsPort
    add_organization_member: AddOrganizationMemberPort
    get_organization_task_list: GetOrganizationTaskListPort
    get_activity_list: GetActivityListPort
    delete_old_activity_logs: DeleteOldActivityLogsPort
    get_organization_project_list: GetOrganizationProjectListPort
    create_project: CreateProjectPort
    get_comment_list: GetCommentListPort
    create_comment: CreateCommentPort
    update_comment: UpdateCommentPort
    delete_comment: DeleteCommentPort
    get_task_attachment_list: GetTaskAttachmentListPort
    create_task_attachment: CreateTaskAttachmentPort
    create_comment_attachment: CreateCommentAttachmentPort
    download_attachment: DownloadAttachmentPort
    delete_attachment: DeleteAttachmentPort
    file_storage: FileStoragePort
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
            notification_repository=self.repositories[NotificationPort],
            authorizer=self.authorizer,
        )
        self.get_organization_task_list = GetOrganizationTaskGetUseCase(
            organization_repository=self.repositories[OrganizationPort],
            task_query_repository=self.repositories[TaskPort],
            authorizer=self.authorizer,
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

    def _verify_authorization(self) -> None:
        for name, dependency in vars(self).items():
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
