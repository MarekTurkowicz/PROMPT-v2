from collections.abc import Callable
from decimal import Decimal

import pytest

from app.finance.adapter.outbound.relational_db.mappers.task_template_mapper import TaskTemplateMapper
from app.finance.adapter.outbound.relational_db.models.task_template import (
    TaskTemplate as TaskTemplateModel,
)
from app.finance.core.domain.entities.task_template import TaskTemplate
from app.finance.core.domain.value_objects.due_days import DueDays
from app.project.core.domain.enums.status_category import StatusCategory
from app.task.core.domain.value_objects.estimated_hours import EstimatedHours
from app.task.core.domain.value_objects.priority import Priority


@pytest.fixture
def template_model() -> TaskTemplateModel:
    model = TaskTemplateModel(
        funding_id=8,
        title="  Final report  ",
        description="Opis",
        priority=4,
        status_id=9,
        status_category="in_progress",
        est_hours=Decimal("2.50"),
        due_days=30,
    )
    model.pk = 5
    return model


def test_maps_model_to_entity(template_model: TaskTemplateModel) -> None:
    assert TaskTemplateMapper.to_entity(template_model) == TaskTemplate(
        id=5,
        funding_id=8,
        title="Final report",
        description="Opis",
        priority=Priority(4),
        status_id=9,
        status_category=StatusCategory.IN_PROGRESS,
        est_hours=EstimatedHours(Decimal("2.50")),
        due_days=DueDays(30),
    )


def test_maps_model_without_optional_defaults(template_model: TaskTemplateModel) -> None:
    template_model.est_hours = None
    template_model.due_days = None

    entity = TaskTemplateMapper.to_entity(template_model)

    assert entity.est_hours is None
    assert entity.due_days is None


def test_maps_entity_to_model(make_task_template: Callable[..., TaskTemplate]) -> None:
    entity = make_task_template(
        description="Opis",
        priority=Priority(2),
        status_id=9,
        status_category=StatusCategory.IN_PROGRESS,
        est_hours=EstimatedHours(Decimal("1.25")),
        due_days=DueDays(7),
    )

    model = TaskTemplateMapper.to_model(entity)

    assert model.pk == 5
    assert model.funding_id == 8
    assert model.title == "Final report"
    assert model.description == "Opis"
    assert model.priority == 2
    assert (model.status_id, model.status_category) == (9, "in_progress")
    assert model.est_hours == Decimal("1.25")
    assert model.due_days == 7
