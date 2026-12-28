from typing import Protocol

from app.project.core.domain.entities.milestone import Milestone
from app.project.core.ports.api.commands.create_milestone_command import CreateMilestoneCommand
from app.shared.core.ports.api.actor import Actor


class CreateMilestonePort(Protocol):
    def execute(self, actor: Actor, command: CreateMilestoneCommand) -> Milestone: ...
