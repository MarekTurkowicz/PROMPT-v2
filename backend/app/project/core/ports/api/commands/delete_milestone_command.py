from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class DeleteMilestoneCommand:
    organization_id: int
    project_id: int
    milestone_id: int
