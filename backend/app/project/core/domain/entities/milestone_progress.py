from dataclasses import dataclass

from app.project.core.domain.entities.milestone import Milestone


@dataclass(frozen=True, slots=True)
class MilestoneProgress:
    """A milestone with its task counts; cancelled tasks are in neither count."""

    milestone: Milestone
    done_tasks: int
    total_tasks: int

    @property
    def percent(self) -> int:
        # Rounded down, so 100 means that every task is done.
        return self.done_tasks * 100 // self.total_tasks if self.total_tasks else 0
