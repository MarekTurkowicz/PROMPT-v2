from typing import Protocol

from app.organization.core.domain.group_members_result import RemoveGroupMembersResult
from app.organization.core.ports.api.commands.remove_members_from_group_command import (
    RemoveMembersFromGroupCommand,
)
from app.shared.core.ports.api.actor import Actor


class RemoveMembersFromGroupPort(Protocol):
    def execute(self, actor: Actor, command: RemoveMembersFromGroupCommand) -> RemoveGroupMembersResult: ...
