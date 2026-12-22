from typing import Protocol

from app.organization.core.domain.group_members_result import AddGroupMembersResult
from app.organization.core.ports.api.commands.add_members_to_group_command import (
    AddMembersToGroupCommand,
)
from app.shared.core.ports.api.actor import Actor


class AddMembersToGroupPort(Protocol):
    def execute(self, actor: Actor, command: AddMembersToGroupCommand) -> AddGroupMembersResult: ...
