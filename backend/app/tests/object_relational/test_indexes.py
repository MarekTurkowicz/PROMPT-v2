import json
import re
import subprocess
import sys
from typing import Any

import pytest
from psycopg2.extensions import cursor

from app.tests.object_relational.relational_indexes import BACKEND
from app.tests.object_relational.test_migrate_or import cur, db  # noqa: F401  (fixtures)

CHECKLIST_IN_TASK = "the checklist is an array inside task, read and written with its row"
ATTACHMENTS_IN_PARENT = "attachments are arrays inside task, comment and expense, read with their row"

# Relational index or FK column -> why the object-relational schema has no counterpart.
NO_COUNTERPART = {
    "checklist_item_task_ix": CHECKLIST_IN_TASK,
    "checklist_item_done_by_id_ix": CHECKLIST_IN_TASK,
    "attachment_task_id_ix": ATTACHMENTS_IN_PARENT,
    "attachment_comment_id_ix": ATTACHMENTS_IN_PARENT,
    "attachment_expense_id_ix": ATTACHMENTS_IN_PARENT,
    "attachment_uploaded_by_id_ix": ATTACHMENTS_IN_PARENT,
}

# (table, method, columns, WHERE)
Shape = tuple[str, str, str, str | None]

INDEXDEF = re.compile(
    r"CREATE (?P<unique>UNIQUE )?INDEX \S+ ON public\.\"?(?P<table>\w+)\"? "
    r"USING (?P<method>\w+) \((?P<columns>.*?)\)(?: NULLS NOT DISTINCT)?(?: WHERE \((?P<where>.*)\))?$"
)


@pytest.fixture(scope="module")
def relational() -> dict[str, Any]:
    result = subprocess.run(
        [sys.executable, "-m", "app.tests.object_relational.relational_indexes"],
        cwd=BACKEND,
        capture_output=True,
        text=True,
        check=True,
    )
    output: dict[str, Any] = json.loads(result.stdout)
    return output


def test_indexes_match_relational_models(cur: cursor, relational: dict[str, Any]) -> None:  # noqa: F811
    cur.execute("SELECT indexname, indexdef FROM pg_indexes WHERE schemaname = 'public'")
    actual: dict[str, Shape] = {}
    unique_first_columns = set()
    for name, indexdef in cur.fetchall():
        match = INDEXDEF.match(indexdef)
        assert match, indexdef
        if not match["unique"]:
            columns = match["columns"].replace('"', "")
            actual[name] = (match["table"], match["method"], columns, match["where"])
        elif match["where"] is None:
            unique_first_columns.add((match["table"], match["columns"].split(", ")[0]))

    expected: dict[str, Shape] = {
        f"{table}_{column}_ix": (table, "btree", column, None)
        for table, column in relational["foreign_keys"]
        if (table, column) not in unique_first_columns
    }
    for index in relational["indexes"]:
        expected[index["name"]] = (index["table"], index["method"], index["columns"], index["where"])

    assert set(NO_COUNTERPART) <= set(expected), "stale exception"
    assert actual == {name: shape for name, shape in expected.items() if name not in NO_COUNTERPART}
