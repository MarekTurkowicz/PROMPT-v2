from typing import Protocol

from app.organization.core.domain.entities.member_group import MemberGroup
from app.organization.core.ports.api.commands.create_group_command import CreateGroupCommand
from app.shared.core.ports.api.actor import Actor


class CreateGroupPort(Protocol):
    def execute(self, actor: Actor, command: CreateGroupCommand) -> MemberGroup: ...
