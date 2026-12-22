from typing import Protocol

from app.organization.core.domain.member_list import MemberListItem
from app.organization.core.ports.api.commands.update_member_profile_command import UpdateMemberProfileCommand
from app.shared.core.ports.api.actor import Actor


class UpdateMemberProfilePort(Protocol):
    def execute(self, actor: Actor, command: UpdateMemberProfileCommand) -> MemberListItem: ...
