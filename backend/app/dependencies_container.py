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
    FundingPort: FundingRepository,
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
    get_organization_funding_list: GetOrganizationFundingListPort
    create_funding: CreateFundingPort
    get_funding: GetFundingPort
    update_funding: UpdateFundingPort
    update_fundings: UpdateFundingsPort
    delete_fundings: DeleteFundingsPort
    get_task_template_list: GetTaskTemplateListPort
    create_task_template: CreateTaskTemplatePort
    update_task_template: UpdateTaskTemplatePort
    update_task_templates: UpdateTaskTemplatesPort
    delete_task_templates: DeleteTaskTemplatesPort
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
