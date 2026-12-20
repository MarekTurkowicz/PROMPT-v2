from datetime import UTC, date, datetime

from app.project.adapter.outbound.relational_db.mappers.project_mapper import ProjectMapper
from app.project.adapter.outbound.relational_db.models.project import Project as ProjectModel
from app.project.core.domain.entities.project import Project as ProjectEntity
from app.project.core.domain.enums.project_status import ProjectStatus


def test_maps_model_to_entity() -> None:
    created_at = datetime(2026, 1, 2, tzinfo=UTC)
    updated_at = datetime(2026, 1, 3, tzinfo=UTC)
    model = ProjectModel(
        organization_id=4,
        owner_id=2,
        name="  Alpha  ",
        description="Opis",
        status=ProjectStatus.ACTIVE,
        start_date=date(2026, 2, 1),
        end_date=date(2026, 3, 1),
        hidden_status_ids=[7, 8],
    )
    model.pk = 9
    model.created_at = created_at
    model.updated_at = updated_at

    entity = ProjectMapper.to_entity(model)

    assert entity == ProjectEntity(
        id=9,
        organization_id=4,
        owner_id=2,
        name="Alpha",
        status=ProjectStatus.ACTIVE,
        description="Opis",
        start_date=date(2026, 2, 1),
        end_date=date(2026, 3, 1),
        hidden_status_ids=(7, 8),
        created_at=created_at,
        updated_at=updated_at,
    )


def test_maps_entity_to_model() -> None:
    created_at = datetime(2026, 1, 2, tzinfo=UTC)
    updated_at = datetime(2026, 1, 3, tzinfo=UTC)
    entity = ProjectEntity(
        id=9,
        organization_id=4,
        owner_id=2,
        name="Alpha",
        status=ProjectStatus.CLOSED,
        description="Opis",
        start_date=date(2026, 2, 1),
        end_date=None,
        hidden_status_ids=(7,),
        created_at=created_at,
        updated_at=updated_at,
    )

    model = ProjectMapper.to_model(entity)

    assert model.pk == 9
    assert model.organization_id == 4
    assert model.owner_id == 2
    assert model.name == "Alpha"
    assert model.status == ProjectStatus.CLOSED
    assert model.description == "Opis"
    assert model.start_date == date(2026, 2, 1)
    assert model.end_date is None
    assert model.hidden_status_ids == [7]
    assert model.created_at == created_at
    assert model.updated_at == updated_at
