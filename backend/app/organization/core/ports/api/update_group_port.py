from typing import Protocol

from app.organization.core.domain.entities.member_group import MemberGroup
from app.organization.core.ports.api.commands.update_group_command import UpdateGroupCommand
from app.shared.core.ports.api.actor import Actor


class UpdateGroupPort(Protocol):
    def execute(self, actor: Actor, command: UpdateGroupCommand) -> MemberGroup: ...
