from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.access.core.ports.user_port import UserPort
from app.activity.core.domain.entities.activity_log import ActivityLog
from app.activity.core.domain.enums.activity_action import ActivityAction
from app.activity.core.domain.enums.entity_type import EntityType
from app.activity.core.ports.spi.db.repositories.activity_log_port import ActivityLogPort
from app.notification.core.application.notification_service import NotificationService
from app.notification.core.domain.enums.notification_reason_enum import NotificationReasonEnum
from app.notification.core.domain.notification_content import organization_invite_content
from app.organization.core.domain.entities.organization_member import (
    OrganizationMember,
)
from app.organization.core.domain.enums.member_status import MemberStatus
from app.organization.core.domain.exceptions import (
    MemberAlreadyExistsError,
    OrganizationNotFoundError,
    UserNotFoundError,
)
from app.organization.core.ports.api.add_organization_member_port import (
    AddOrganizationMemberPort,
)
from app.organization.core.ports.api.commands.add_organization_member_command import (
    AddOrganizationMemberCommand,
)
from app.organization.core.ports.spi.db.repositories.organization_member_port import (
    OrganizationMemberPort,
)
from app.organization.core.ports.spi.db.repositories.organization_port import (
    OrganizationPort,
)
from app.shared.core.ports.api.actor import Actor


class AddOrganizationMemberUseCase(AddOrganizationMemberPort):
    def __init__(
        self,
        organization_repository: OrganizationPort,
        member_repository: OrganizationMemberPort,
        user_repository: UserPort,
        activity_log_repository: ActivityLogPort,
        notification_service: NotificationService,
        authorizer: Authorizer,
    ) -> None:
        self._organization_repository = organization_repository
        self._member_repository = member_repository
        self._user_repository = user_repository
        self._activity_log_repository = activity_log_repository
        self._notification_service = notification_service
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.ADD_ORGANIZATION_MEMBER)
    def execute(self, actor: Actor, command: AddOrganizationMemberCommand) -> OrganizationMember:
        organization = self._organization_repository.get_by_id(command.organization_id)
        if organization is None:
            raise OrganizationNotFoundError(command.organization_id)
        if not self._user_repository.exists_by_id(command.user_id):
            raise UserNotFoundError(command.user_id)
        if self._member_repository.exists(command.organization_id, command.user_id):
            raise MemberAlreadyExistsError(command.organization_id, command.user_id)

        new_member = OrganizationMember(
            id=None,
            organization_id=command.organization_id,
            user_id=command.user_id,
            status=MemberStatus.INVITED,
            email=command.email,
            phone=command.phone,
            job_title=command.job_title,
            avatar_url=command.avatar_url,
        )
        created_member = self._member_repository.create_obj(new_member)
        if created_member.id is None:
            raise ValueError("The repository must return the saved member with an id.")

        # A superuser may invite without being a member, so the log entry can have no actor.
        inviter = self._member_repository.get_member_by_user_id(command.organization_id, actor.user_id)
        entry = self._activity_log_repository.create_log_entry(
            ActivityLog(
                id=None,
                organization_id=command.organization_id,
                actor_id=None if inviter is None else inviter.id,
                entity_type=EntityType.ORGANIZATION_MEMBER,
                entity_id=created_member.id,
                action=ActivityAction.INVITED,
            )
        )
        self._notification_service.send_notifications(
            entry,
            [created_member.id],
            NotificationReasonEnum.ACTIVITY,
            organization_invite_content(organization.name),
        )
        return created_member
