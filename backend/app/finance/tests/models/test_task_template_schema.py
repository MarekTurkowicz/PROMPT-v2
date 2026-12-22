import pytest

from app.finance.adapter.outbound.object_relational_db.models.task_template import TASK_TEMPLATE
from app.finance.adapter.outbound.relational_db.models.task_template import TaskTemplate

# Every template is mandatory, and the task status belongs to the task, not to the requirement.
REMOVED_COLUMNS = ["mandatory", "default_status"]


@pytest.mark.parametrize("column", REMOVED_COLUMNS)
def test_relational_task_template_has_no_removed_column(column: str) -> None:
    field_names = {field.name for field in TaskTemplate._meta.get_fields()}

    assert column not in field_names


@pytest.mark.parametrize("column", REMOVED_COLUMNS)
def test_object_relational_task_template_has_no_removed_column(column: str) -> None:
    assert column not in TASK_TEMPLATE.sql
