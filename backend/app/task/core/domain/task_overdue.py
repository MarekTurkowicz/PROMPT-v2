from datetime import date


# TODO TaskStatus - do dodania
def task_is_overdue(due_date: date | None, today: date) -> bool:
    return (
        due_date is not None and due_date < today
        # and category in OVERDUE_CATEGORIES
    )
