from typing import Protocol

from app.project.core.domain.entities.project import Project
from app.project.core.ports.api.commands.create_project_command import CreateProjectCommand
from app.shared.core.ports.api.actor import Actor


class CreateProjectPort(Protocol):
    def execute(self, actor: Actor, command: CreateProjectCommand) -> Project: ...
