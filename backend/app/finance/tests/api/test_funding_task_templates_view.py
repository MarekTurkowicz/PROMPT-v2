from collections.abc import Callable
from decimal import Decimal

import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.response import Response

from app.finance.adapter.inbound.django.task_template_view import (
    FundingTaskTemplateDetailsView,
    FundingTaskTemplatesView,
)
from app.finance.core.domain.entities.task_template import TaskTemplate
from app.finance.core.domain.enums.task_template_skip_reason import TaskTemplateSkipReason
from app.finance.core.domain.exceptions import (
    FundingNotFoundError,
    InvalidTaskTemplateTitleError,
    TaskTemplateNotFoundError,
)
from app.finance.core.domain.task_template_bulk_results import (
    DeleteTaskTemplatesResult,
    SkippedTaskTemplate,
    UpdateTaskTemplatesResult,
)
from app.finance.core.domain.value_objects.due_days import DueDays
from app.finance.core.ports.api.commands.create_task_template_command import CreateTaskTemplateCommand
from app.finance.core.ports.api.commands.delete_task_templates_command import DeleteTaskTemplatesCommand
from app.finance.core.ports.api.commands.update_task_template_command import UpdateTaskTemplateCommand
from app.finance.core.ports.api.commands.update_task_templates_command import UpdateTaskTemplatesCommand
from app.finance.core.ports.api.queries.get_task_template_list_query import GetTaskTemplateListQuery
from app.finance.tests.api.support import TASK_TEMPLATE_URL, TASK_TEMPLATES_URL, UseCaseFake
from app.shared.core.domain.constants import BULK_IDS_MAX
from app.shared.core.ports.api.actor import Actor
from app.task.core.domain.constants import TASK_DESCRIPTION_MAX_LENGTH
from app.task.core.domain.value_objects.estimated_hours import EstimatedHours
from app.task.core.domain.value_objects.priority import Priority

CallView = Callable[..., Response]


@pytest.fixture
def template(make_task_template: Callable[..., TaskTemplate]) -> TaskTemplate:
    return make_task_template(
        description="Opis",
        priority=Priority(4),
        est_hours=EstimatedHours(Decimal("2.50")),
        due_days=DueDays(30),
    )


@pytest.fixture
def get_templates(call_view: CallView, use_case: UseCaseFake) -> Callable[..., Response]:
    view = FundingTaskTemplatesView.as_view(get_task_template_list=use_case)

    def get(authenticated: bool = True) -> Response:
        return call_view(
            view, "get", TASK_TEMPLATES_URL, authenticated=authenticated, organization_id=4, funding_id=8
        )

    return get


def test_url_is_nested_under_the_funding() -> None:
    url = reverse("get-funding-task-templates-list", kwargs={"organization_id": 4, "funding_id": 8})

    assert url == TASK_TEMPLATES_URL


def test_returns_task_templates(
    get_templates: Callable[..., Response], use_case: UseCaseFake, template: TaskTemplate
) -> None:
    use_case.result = (template,)

    response = get_templates()

    assert response.status_code == status.HTTP_200_OK
    assert response.data == {
        "items": [
            {
                "id": 5,
                "funding_id": 8,
                "title": "Final report",
                "description": "Opis",
                "status_id": None,
                "status_category": "todo",
                "priority": 4,
                "est_hours": "2.50",
                "due_days": 30,
            }
        ]
    }
    assert use_case.actor == Actor(user_id=4, is_superuser=False)
    assert use_case.argument == GetTaskTemplateListQuery(organization_id=4, funding_id=8)


def test_missing_funding_is_not_found(get_templates: Callable[..., Response], use_case: UseCaseFake) -> None:
    use_case.error = FundingNotFoundError(8)

    response = get_templates()

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.data["code"] == "finance.funding_not_found"


def test_requires_authentication(get_templates: Callable[..., Response], use_case: UseCaseFake) -> None:
    response = get_templates(authenticated=False)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert use_case.argument is None


@pytest.fixture
def template_payload() -> dict[str, object]:
    return {
        "id": 5,
        "funding_id": 8,
        "title": "Final report",
        "description": "Opis",
        "status_id": None,
        "status_category": "todo",
        "priority": 4,
        "est_hours": "2.50",
        "due_days": 30,
    }


@pytest.fixture
def create_template(
    call_view: CallView, use_case: UseCaseFake, template: TaskTemplate
) -> Callable[..., Response]:
    use_case.result = template
    view = FundingTaskTemplatesView.as_view(create_task_template=use_case)

    def post(body: dict[str, object], authenticated: bool = True) -> Response:
        return call_view(
            view,
            "post",
            TASK_TEMPLATES_URL,
            body=body,
            authenticated=authenticated,
            organization_id=4,
            funding_id=8,
        )

    return post


def test_creates_task_template(
    create_template: Callable[..., Response], use_case: UseCaseFake, template_payload: dict[str, object]
) -> None:
    response = create_template(
        {
            "title": "Final report",
            "description": "Opis",
            "priority": 4,
            "est_hours": "2.50",
            "due_days": 30,
        }
    )

    assert response.status_code == status.HTTP_201_CREATED
    assert response.data == template_payload
    assert use_case.actor == Actor(user_id=4, is_superuser=False)
    assert use_case.argument == CreateTaskTemplateCommand(
        organization_id=4,
        funding_id=8,
        title="Final report",
        description="Opis",
        priority=4,
        est_hours=Decimal("2.50"),
        due_days=30,
    )


def test_create_fills_defaults(create_template: Callable[..., Response], use_case: UseCaseFake) -> None:
    create_template({"title": "Report"})

    assert use_case.argument == CreateTaskTemplateCommand(organization_id=4, funding_id=8, title="Report")


@pytest.mark.parametrize(
    "body",
    [
        {},
        {"title": "R", "priority": "high"},
        {"title": "R", "est_hours": "1.234"},
        {"title": "R", "est_hours": "10000.00"},
        {"title": "R", "due_days": "soon"},
        {"title": "R", "description": "a" * (TASK_DESCRIPTION_MAX_LENGTH + 1)},
    ],
    ids=[
        "no-title",
        "priority-not-a-number",
        "three-decimals",
        "hours-over-numeric-6-2",
        "days-not-a-number",
        "too-long-description",
    ],
)
def test_create_rejects_malformed_body(
    create_template: Callable[..., Response], use_case: UseCaseFake, body: dict[str, object]
) -> None:
    response = create_template(body)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert use_case.argument is None


def test_create_returns_domain_error_code(
    create_template: Callable[..., Response], use_case: UseCaseFake
) -> None:
    use_case.error = InvalidTaskTemplateTitleError("a" * 201, "too long")

    response = create_template({"title": "a" * 201})

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.data["code"] == "finance.invalid_task_template_title"


def test_create_requires_authentication(
    create_template: Callable[..., Response], use_case: UseCaseFake
) -> None:
    response = create_template({"title": "Report"}, authenticated=False)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert use_case.argument is None


@pytest.fixture
def update_template(
    call_view: CallView, use_case: UseCaseFake, template: TaskTemplate
) -> Callable[..., Response]:
    use_case.result = template
    view = FundingTaskTemplateDetailsView.as_view(update_task_template=use_case)

    def patch(body: dict[str, object], authenticated: bool = True) -> Response:
        return call_view(
            view,
            "patch",
            TASK_TEMPLATE_URL,
            body=body,
            authenticated=authenticated,
            organization_id=4,
            funding_id=8,
            task_template_id=5,
        )

    return patch


def test_template_url_is_nested_under_the_funding() -> None:
    url = reverse(
        "funding-task-template-details", kwargs={"organization_id": 4, "funding_id": 8, "task_template_id": 5}
    )

    assert url == TASK_TEMPLATE_URL


def test_updates_only_sent_template_fields(
    update_template: Callable[..., Response], use_case: UseCaseFake, template_payload: dict[str, object]
) -> None:
    response = update_template({"title": "Annual report", "est_hours": None})

    assert response.status_code == status.HTTP_200_OK
    assert response.data == template_payload
    assert use_case.actor == Actor(user_id=4, is_superuser=False)
    assert use_case.argument == UpdateTaskTemplateCommand(
        organization_id=4, funding_id=8, task_template_id=5, title="Annual report", est_hours=None
    )


@pytest.mark.parametrize(
    "body",
    [
        {},
        {"title": None},
        {"priority": "high"},
        {"est_hours": "1.234"},
        {"description": "a" * (TASK_DESCRIPTION_MAX_LENGTH + 1)},
    ],
    ids=["empty", "null-title", "priority-not-a-number", "three-decimals", "too-long-description"],
)
def test_update_template_rejects_malformed_body(
    update_template: Callable[..., Response], use_case: UseCaseFake, body: dict[str, object]
) -> None:
    response = update_template(body)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert use_case.argument is None


def test_update_of_missing_template_is_not_found(
    update_template: Callable[..., Response], use_case: UseCaseFake
) -> None:
    use_case.error = TaskTemplateNotFoundError(5)

    response = update_template({"title": "New"})

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.data["code"] == "finance.task_template_not_found"


def test_update_template_requires_authentication(
    update_template: Callable[..., Response], use_case: UseCaseFake
) -> None:
    response = update_template({"title": "New"}, authenticated=False)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert use_case.argument is None


@pytest.fixture
def update_templates(call_view: CallView, use_case: UseCaseFake) -> Callable[..., Response]:
    use_case.result = UpdateTaskTemplatesResult(updated_task_template_ids=(), skipped=())
    view = FundingTaskTemplatesView.as_view(update_task_templates=use_case)

    def patch(body: dict[str, object], authenticated: bool = True) -> Response:
        return call_view(
            view,
            "patch",
            TASK_TEMPLATES_URL,
            body=body,
            authenticated=authenticated,
            organization_id=4,
            funding_id=8,
        )

    return patch


def test_updates_selected_templates_and_reports_skipped(
    update_templates: Callable[..., Response], use_case: UseCaseFake
) -> None:
    use_case.result = UpdateTaskTemplatesResult(
        updated_task_template_ids=(1, 2),
        skipped=(SkippedTaskTemplate(9, TaskTemplateSkipReason.TASK_TEMPLATE_NOT_FOUND),),
    )

    response = update_templates({"task_template_ids": [1, 2, 9], "priority": 5, "due_days": None})

    assert response.status_code == status.HTTP_200_OK
    assert response.data == {
        "updated_task_template_ids": [1, 2],
        "skipped": [{"task_template_id": 9, "reason": "task_template_not_found"}],
    }
    assert use_case.actor == Actor(user_id=4, is_superuser=False)
    assert use_case.argument == UpdateTaskTemplatesCommand(
        organization_id=4,
        funding_id=8,
        task_template_ids=(1, 2, 9),
        priority=5,
        due_days=None,
    )


@pytest.mark.parametrize(
    "body",
    [
        {"task_template_ids": [1]},
        {"priority": 5},
        {"task_template_ids": [], "priority": 5},
        {"task_template_ids": [0], "priority": 5},
        {"task_template_ids": list(range(1, BULK_IDS_MAX + 2)), "priority": 5},
    ],
    ids=["no-change", "no-ids", "empty-ids", "zero-id", "too-many-ids"],
)
def test_update_templates_rejects_malformed_body(
    update_templates: Callable[..., Response], use_case: UseCaseFake, body: dict[str, object]
) -> None:
    response = update_templates(body)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert use_case.argument is None


def test_update_templates_ignores_fields_that_differ_per_template(
    update_templates: Callable[..., Response], use_case: UseCaseFake
) -> None:
    update_templates({"task_template_ids": [1], "priority": 2, "title": "Same", "description": "Same"})

    assert use_case.argument == UpdateTaskTemplatesCommand(
        organization_id=4, funding_id=8, task_template_ids=(1,), priority=2
    )


def test_update_templates_requires_authentication(
    update_templates: Callable[..., Response], use_case: UseCaseFake
) -> None:
    response = update_templates({"task_template_ids": [1], "priority": 2}, authenticated=False)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert use_case.argument is None


@pytest.fixture
def delete_templates(call_view: CallView, use_case: UseCaseFake) -> Callable[..., Response]:
    use_case.result = DeleteTaskTemplatesResult(deleted_task_template_ids=(), skipped=())
    view = FundingTaskTemplatesView.as_view(delete_task_templates=use_case)

    def delete(query: str, authenticated: bool = True) -> Response:
        return call_view(
            view,
            "delete",
            TASK_TEMPLATES_URL + query,
            authenticated=authenticated,
            organization_id=4,
            funding_id=8,
        )

    return delete


def test_deletes_selected_templates_and_reports_skipped(
    delete_templates: Callable[..., Response], use_case: UseCaseFake
) -> None:
    use_case.result = DeleteTaskTemplatesResult(
        deleted_task_template_ids=(1, 2),
        skipped=(SkippedTaskTemplate(9, TaskTemplateSkipReason.TASK_TEMPLATE_NOT_FOUND),),
    )

    response = delete_templates("?task_template_ids=1,2,9")

    assert response.status_code == status.HTTP_200_OK
    assert response.data == {
        "deleted_task_template_ids": [1, 2],
        "skipped": [{"task_template_id": 9, "reason": "task_template_not_found"}],
    }
    assert use_case.actor == Actor(user_id=4, is_superuser=False)
    assert use_case.argument == DeleteTaskTemplatesCommand(
        organization_id=4, funding_id=8, task_template_ids=(1, 2, 9)
    )


@pytest.mark.parametrize(
    "query",
    [
        "",
        "?task_template_ids=",
        "?task_template_ids=a,2",
        "?task_template_ids=0",
        "?task_template_ids=" + ",".join(["1"] * (BULK_IDS_MAX + 1)),
    ],
    ids=["no-ids", "empty-ids", "not-a-number", "zero-id", "too-many-ids"],
)
def test_delete_templates_rejects_malformed_ids(
    delete_templates: Callable[..., Response], use_case: UseCaseFake, query: str
) -> None:
    response = delete_templates(query)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert use_case.argument is None


def test_delete_templates_of_missing_funding_is_not_found(
    delete_templates: Callable[..., Response], use_case: UseCaseFake
) -> None:
    use_case.error = FundingNotFoundError(8)

    response = delete_templates("?task_template_ids=1")

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.data["code"] == "finance.funding_not_found"


def test_delete_templates_requires_authentication(
    delete_templates: Callable[..., Response], use_case: UseCaseFake
) -> None:
    response = delete_templates("?task_template_ids=1", authenticated=False)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert use_case.argument is None
