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
from app.access.core.ports.spi.db.repositories.group_access_port import GroupAccessPort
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
from app.organization.core.application.remove_members_from_group_use_case import (
    RemoveMembersFromGroupUseCase,
)
from app.organization.core.application.update_group_use_case import UpdateGroupUseCase
from app.organization.core.application.update_organization_settings_use_case import (
    UpdateOrganizationSettingsUseCase,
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
from app.organization.core.ports.api.remove_members_from_group_port import (
    RemoveMembersFromGroupPort,
)
from app.organization.core.ports.api.update_group_port import UpdateGroupPort
from app.organization.core.ports.api.update_organization_settings_port import (
    UpdateOrganizationSettingsPort,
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
    MemberGroupPort: MemberGroupRepository,
    GroupAccessPort: GroupAccessRepository,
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
    get_group_list: GetGroupListPort
    create_group: CreateGroupPort
    update_group: UpdateGroupPort
    delete_group: DeleteGroupPort
    add_members_to_group: AddMembersToGroupPort
    remove_members_from_group: RemoveMembersFromGroupPort
    repositories: dict[type, Any]

    def __init__(self) -> None:
        self._create_repositories()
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
