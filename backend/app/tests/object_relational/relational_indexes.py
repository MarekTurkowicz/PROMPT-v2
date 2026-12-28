"""Prints the indexes of the relational models as JSON.

Run as a separate process: some model files are not registered in app/models.py, and importing them
in the test process would register them for every other test, without tables in its database.
"""

import json
from importlib import import_module
from pathlib import Path

import django

BACKEND = Path(__file__).resolve().parents[3]


def where_clause(model, condition) -> str:  # type: ignore[no-untyped-def]
    sql = str(model._default_manager.filter(condition).order_by().query)
    return sql.split(" WHERE ", 1)[1].replace(f'"{model._meta.db_table}".', "").replace('"', "")


def main() -> None:
    django.setup()

    from django.apps import apps
    from django.db.models import ForeignKey

    for path in BACKEND.glob("app/*/adapter/outbound/relational_db/models/[!_]*.py"):
        import_module(".".join(path.relative_to(BACKEND).with_suffix("").parts))

    foreign_keys = []
    indexes = []
    for model in apps.get_app_config("app").get_models():
        table = model._meta.db_table
        foreign_keys += [
            [table, field.column]
            for field in model._meta.local_fields
            if isinstance(field, ForeignKey) and field.db_index  # type: ignore[attr-defined]
        ]
        column_of = {field.name: field.column for field in model._meta.local_fields}
        for index in model._meta.indexes:
            columns = ", ".join(
                f"{column_of[name]}{' DESC' if order else ''}" for name, order in index.fields_orders
            )
            indexes.append(
                {
                    "name": index.name,
                    "table": table,
                    "method": "gin" if index.suffix == "gin" else "btree",
                    "columns": columns,
                    "where": where_clause(model, index.condition) if index.condition else None,
                }
            )
    print(json.dumps({"foreign_keys": foreign_keys, "indexes": indexes}))


if __name__ == "__main__":
    main()
