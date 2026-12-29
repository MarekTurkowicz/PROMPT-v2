from typing import Protocol

from app.project.core.ports.api.commands.delete_milestone_command import DeleteMilestoneCommand
from app.shared.core.ports.api.actor import Actor


class DeleteMilestonePort(Protocol):
    def execute(self, actor: Actor, command: DeleteMilestoneCommand) -> None: ...
