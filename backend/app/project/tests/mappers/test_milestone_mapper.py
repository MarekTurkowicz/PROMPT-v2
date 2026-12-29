from datetime import UTC, date, datetime

from app.project.adapter.outbound.relational_db.mappers.milestone_mapper import MilestoneMapper
from app.project.core.domain.entities.milestone import Milestone
from app.project.core.domain.enums.milestone_status import MilestoneStatus


def test_maps_milestone_to_model_and_back() -> None:
    milestone = Milestone(
        id=3,
        project_id=8,
        name="Design",
        status=MilestoneStatus.ACTIVE,
        due_date=date(2026, 3, 1),
        position=2,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
        updated_at=datetime(2026, 1, 2, tzinfo=UTC),
    )
    model = MilestoneMapper.to_model(milestone)
    assert model.status == "active"
    assert MilestoneMapper.to_entity(model) == milestone
