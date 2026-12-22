import pytest

from app.finance.adapter.outbound.object_relational_db.models.task_template import TASK_TEMPLATE
from app.finance.adapter.outbound.relational_db.models.task_template import TaskTemplate
from app.finance.core.domain.entities.task_template import TaskTemplate as TaskTemplateEntity
from app.task.core.domain.entities.task import Task

# The due date of a task is a day, a template knows only the number of days.
TEMPLATE_ONLY_FIELDS = {"funding_id", "due_days"}


def test_template_fields_are_named_as_in_the_task() -> None:
    template_fields = set(TaskTemplateEntity.__dataclass_fields__)

    assert template_fields - TEMPLATE_ONLY_FIELDS <= set(Task.__dataclass_fields__)


def test_relational_template_has_no_mandatory_flag() -> None:
    assert "mandatory" not in {field.name for field in TaskTemplate._meta.get_fields()}


@pytest.mark.parametrize("column", ["mandatory", "default_"])
def test_object_relational_template_has_no_removed_column(column: str) -> None:
    assert column not in TASK_TEMPLATE.sql
