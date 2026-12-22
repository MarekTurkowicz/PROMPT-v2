from collections.abc import Callable
from decimal import Decimal

import pytest

from app.finance.adapter.outbound.relational_db.mappers.task_template_mapper import TaskTemplateMapper
from app.finance.adapter.outbound.relational_db.models.task_template import (
    TaskTemplate as TaskTemplateModel,
)
from app.finance.core.domain.entities.task_template import TaskTemplate
from app.finance.core.domain.value_objects.due_days import DueDays
from app.task.core.domain.value_objects.estimated_hours import EstimatedHours
from app.task.core.domain.value_objects.priority import Priority


@pytest.fixture
def template_model() -> TaskTemplateModel:
    model = TaskTemplateModel(
        funding_id=8,
        title="  Final report  ",
        description="Opis",
        default_priority=4,
        default_est_hours=Decimal("2.50"),
        default_due_days=30,
    )
    model.pk = 5
    return model


def test_maps_model_to_entity(template_model: TaskTemplateModel) -> None:
    assert TaskTemplateMapper.to_entity(template_model) == TaskTemplate(
        id=5,
        funding_id=8,
        title="Final report",
        description="Opis",
        default_priority=Priority(4),
        default_est_hours=EstimatedHours(Decimal("2.50")),
        default_due_days=DueDays(30),
    )


def test_maps_model_without_optional_defaults(template_model: TaskTemplateModel) -> None:
    template_model.default_est_hours = None
    template_model.default_due_days = None

    entity = TaskTemplateMapper.to_entity(template_model)

    assert entity.default_est_hours is None
    assert entity.default_due_days is None


def test_maps_entity_to_model(make_task_template: Callable[..., TaskTemplate]) -> None:
    entity = make_task_template(
        description="Opis",
        default_priority=Priority(2),
        default_est_hours=EstimatedHours(Decimal("1.25")),
        default_due_days=DueDays(7),
    )

    model = TaskTemplateMapper.to_model(entity)

    assert model.pk == 5
    assert model.funding_id == 8
    assert model.title == "Final report"
    assert model.description == "Opis"
    assert model.default_priority == 2
    assert model.default_est_hours == Decimal("1.25")
    assert model.default_due_days == 7
    assert model.default_status_id is None
