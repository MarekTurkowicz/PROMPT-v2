from app.finance.adapter.outbound.object_relational_db.models.task_template import TASK_TEMPLATE
from app.finance.adapter.outbound.relational_db.models.task_template import TaskTemplate


def test_relational_task_template_has_no_mandatory_flag() -> None:
    field_names = {field.name for field in TaskTemplate._meta.get_fields()}

    assert "mandatory" not in field_names


def test_object_relational_task_template_has_no_mandatory_flag() -> None:
    assert "mandatory" not in TASK_TEMPLATE.sql
