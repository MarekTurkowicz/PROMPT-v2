from typing import Protocol

from app.organization.core.domain.member_list import MemberListItem
from app.organization.core.ports.api.commands.update_own_member_profile_command import (
    UpdateOwnMemberProfileCommand,
)
from app.shared.core.ports.api.actor import Actor


class UpdateOwnMemberProfilePort(Protocol):
    def execute(self, actor: Actor, command: UpdateOwnMemberProfileCommand) -> MemberListItem: ...
