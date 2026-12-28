from collections.abc import Mapping

from app.activity.core.domain.entities.activity_log import ActivityLog
from app.activity.core.domain.enums.activity_action import ActivityAction
from app.activity.core.domain.enums.entity_type import EntityType
from app.activity.core.ports.spi.db.repositories.activity_log_port import ActivityLogPort
from app.organization.core.ports.spi.db.repositories.organization_member_port import (
    OrganizationMemberPort,
)
from app.project.core.domain.entities.milestone import Milestone
from app.project.core.domain.exceptions import MilestoneNotFoundError, ProjectNotFoundError
from app.project.core.ports.spi.db.repositories.project_port import ProjectPort
from app.shared.core.ports.api.actor import Actor


def check_project(projects: ProjectPort, organization_id: int, project_id: int) -> None:
    if not projects.exists_in_organization(project_id, organization_id):
        raise ProjectNotFoundError(project_id)


def get_project_milestone(
    projects: ProjectPort, organization_id: int, project_id: int, milestone_id: int
) -> Milestone:
    check_project(projects, organization_id, project_id)
    milestone = projects.get_milestone(project_id, milestone_id)
    if milestone is None:
        raise MilestoneNotFoundError(milestone_id)
    return milestone


def milestone_values(milestone: Milestone) -> dict[str, object]:
    """The user-editable fields, in the form kept in the activity log."""
    return {
        "name": milestone.name,
        "status": milestone.status.value,
        "due_date": None if milestone.due_date is None else milestone.due_date.isoformat(),
        "position": milestone.position,
    }


def log_milestone_change(
    activity_log: ActivityLogPort,
    members: OrganizationMemberPort,
    actor: Actor,
    organization_id: int,
    milestone_id: int,
    action: ActivityAction,
    changes: Mapping[str, tuple[object, object]],
) -> None:
    # A superuser may act without being a member, so the log entry can have no actor.
    member = members.get_member_by_user_id(organization_id, actor.user_id)
    activity_log.create_log_entry(
        ActivityLog(
            id=None,
            organization_id=organization_id,
            actor_id=None if member is None else member.id,
            entity_type=EntityType.MILESTONE,
            entity_id=milestone_id,
            action=action,
            changes=changes,
        )
    )
