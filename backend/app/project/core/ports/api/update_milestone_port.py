from typing import Protocol

from app.project.core.domain.entities.milestone import Milestone
from app.project.core.ports.api.commands.update_milestone_command import UpdateMilestoneCommand
from app.shared.core.ports.api.actor import Actor


class UpdateMilestonePort(Protocol):
    def execute(self, actor: Actor, command: UpdateMilestoneCommand) -> Milestone: ...
