from collections.abc import Callable
from dataclasses import replace
from decimal import Decimal

import pytest

from app.access.core.application.authorizer import Authorizer
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.access.core.domain.exceptions import AccessDeniedError
from app.finance.core.application.create_task_template_use_case import CreateTaskTemplateUseCase
from app.finance.core.application.delete_task_templates_use_case import DeleteTaskTemplatesUseCase
from app.finance.core.application.get_task_template_list_use_case import GetTaskTemplateListUseCase
from app.finance.core.application.update_task_template_use_case import UpdateTaskTemplateUseCase
from app.finance.core.application.update_task_templates_use_case import UpdateTaskTemplatesUseCase
from app.finance.core.domain.entities.funding import Funding
from app.finance.core.domain.entities.task_template import TaskTemplate
from app.finance.core.domain.enums.task_template_skip_reason import TaskTemplateSkipReason
from app.finance.core.domain.exceptions import (
    FundingNotFoundError,
    InvalidDueDaysError,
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
from app.finance.tests.fakes import CREATED_TEMPLATE_ID, FundingRepositoryFake
from app.shared.core.ports.api.actor import Actor
from app.task.core.domain.exceptions import InvalidEstimatedHoursError, InvalidPriorityError
from app.task.core.domain.value_objects.estimated_hours import EstimatedHours
from app.task.core.domain.value_objects.priority import Priority

MakeTemplate = Callable[..., TaskTemplate]

ALL_TEMPLATE_PERMISSIONS = frozenset(
    {
        PermissionEnum.GET_TASK_TEMPLATE_LIST,
        PermissionEnum.CREATE_TASK_TEMPLATE,
        PermissionEnum.UPDATE_TASK_TEMPLATE,
        PermissionEnum.UPDATE_TASK_TEMPLATES,
        PermissionEnum.DELETE_TASK_TEMPLATES,
    }
)


def without(permission: PermissionEnum) -> frozenset[PermissionEnum]:
    return ALL_TEMPLATE_PERMISSIONS - {permission}


@pytest.fixture
def permissions() -> frozenset[PermissionEnum]:
    return ALL_TEMPLATE_PERMISSIONS


@pytest.fixture
def stored(funding_repository: FundingRepositoryFake, funding: Funding) -> Funding:
    funding_repository.add(funding)
    return funding


# --- GetTaskTemplateList


@pytest.fixture
def get_list(funding_repository: FundingRepositoryFake, authorizer: Authorizer) -> GetTaskTemplateListUseCase:
    return GetTaskTemplateListUseCase(funding_repository, authorizer)


def test_lists_task_templates_of_the_funding(
    get_list: GetTaskTemplateListUseCase,
    funding_repository: FundingRepositoryFake,
    funding: Funding,
    make_task_template: MakeTemplate,
    actor: Actor,
) -> None:
    funding_repository.add(funding)
    first, second = make_task_template(id=1), make_task_template(id=2)
    funding_repository.templates = [first, second, make_task_template(id=3, funding_id=9)]

    templates = get_list.execute(actor, GetTaskTemplateListQuery(organization_id=4, funding_id=8))

    assert templates == (first, second)


@pytest.mark.parametrize("organization_id", [5, None], ids=["other-organization", "without-organization"])
def test_list_hides_foreign_funding(
    get_list: GetTaskTemplateListUseCase,
    funding_repository: FundingRepositoryFake,
    make_funding: Callable[..., Funding],
    make_task_template: MakeTemplate,
    actor: Actor,
    organization_id: int | None,
) -> None:
    funding_repository.add(make_funding(organization_id=organization_id))
    funding_repository.templates = [make_task_template()]

    with pytest.raises(FundingNotFoundError):
        get_list.execute(actor, GetTaskTemplateListQuery(organization_id=4, funding_id=8))


def test_list_of_missing_funding_is_not_found(get_list: GetTaskTemplateListUseCase, actor: Actor) -> None:
    with pytest.raises(FundingNotFoundError):
        get_list.execute(actor, GetTaskTemplateListQuery(organization_id=4, funding_id=8))


@pytest.mark.parametrize("permissions", [without(PermissionEnum.GET_TASK_TEMPLATE_LIST)])
def test_list_without_permission_is_denied(
    get_list: GetTaskTemplateListUseCase,
    funding_repository: FundingRepositoryFake,
    funding: Funding,
    actor: Actor,
) -> None:
    funding_repository.add(funding)

    with pytest.raises(AccessDeniedError):
        get_list.execute(actor, GetTaskTemplateListQuery(organization_id=4, funding_id=8))


# --- CreateTaskTemplate


@pytest.fixture
def create(funding_repository: FundingRepositoryFake, authorizer: Authorizer) -> CreateTaskTemplateUseCase:
    return CreateTaskTemplateUseCase(funding_repository, authorizer)


def test_creates_task_template_of_the_funding(
    create: CreateTaskTemplateUseCase,
    funding_repository: FundingRepositoryFake,
    stored: Funding,
    make_task_template: MakeTemplate,
    actor: Actor,
) -> None:
    created = create.execute(
        actor,
        CreateTaskTemplateCommand(
            organization_id=4,
            funding_id=8,
            title="  Final report  ",
            priority=5,
            description="Opis",
            est_hours=Decimal("4.50"),
            due_days=30,
        ),
    )

    expected = make_task_template(
        id=None,
        title="Final report",
        description="Opis",
        priority=Priority(5),
        est_hours=EstimatedHours(Decimal("4.50")),
        due_days=DueDays(30),
    )
    assert created == replace(expected, id=CREATED_TEMPLATE_ID)
    assert funding_repository.created_templates == [expected]


def test_create_uses_default_priority_and_no_optional_defaults(
    create: CreateTaskTemplateUseCase,
    funding_repository: FundingRepositoryFake,
    stored: Funding,
    actor: Actor,
) -> None:
    create.execute(actor, CreateTaskTemplateCommand(organization_id=4, funding_id=8, title="Report"))

    (created,) = funding_repository.created_templates
    assert created.priority == Priority(3)
    assert created.est_hours is None
    assert created.due_days is None


@pytest.mark.parametrize(
    ("command", "error_type"),
    [
        (
            CreateTaskTemplateCommand(organization_id=4, funding_id=8, title="  "),
            InvalidTaskTemplateTitleError,
        ),
        (
            CreateTaskTemplateCommand(organization_id=4, funding_id=8, title="R", priority=6),
            InvalidPriorityError,
        ),
        (
            CreateTaskTemplateCommand(organization_id=4, funding_id=8, title="R", est_hours=Decimal("0")),
            InvalidEstimatedHoursError,
        ),
        (
            CreateTaskTemplateCommand(organization_id=4, funding_id=8, title="R", due_days=-1),
            InvalidDueDaysError,
        ),
    ],
    ids=["blank-title", "priority-out-of-range", "zero-hours", "negative-days"],
)
def test_create_rejects_invalid_template_without_saving(
    create: CreateTaskTemplateUseCase,
    funding_repository: FundingRepositoryFake,
    stored: Funding,
    actor: Actor,
    command: CreateTaskTemplateCommand,
    error_type: type[Exception],
) -> None:
    with pytest.raises(error_type):
        create.execute(actor, command)

    assert funding_repository.created_templates == []


@pytest.mark.parametrize("organization_id", [5, None], ids=["other-organization", "without-organization"])
def test_create_for_foreign_funding_is_not_found(
    create: CreateTaskTemplateUseCase,
    funding_repository: FundingRepositoryFake,
    make_funding: Callable[..., Funding],
    actor: Actor,
    organization_id: int | None,
) -> None:
    funding_repository.add(make_funding(organization_id=organization_id))

    with pytest.raises(FundingNotFoundError):
        create.execute(actor, CreateTaskTemplateCommand(organization_id=4, funding_id=8, title="Report"))

    assert funding_repository.created_templates == []


@pytest.mark.parametrize("permissions", [without(PermissionEnum.CREATE_TASK_TEMPLATE)])
def test_create_without_permission_is_denied(
    create: CreateTaskTemplateUseCase,
    funding_repository: FundingRepositoryFake,
    stored: Funding,
    actor: Actor,
) -> None:
    with pytest.raises(AccessDeniedError):
        create.execute(actor, CreateTaskTemplateCommand(organization_id=4, funding_id=8, title="Report"))

    assert funding_repository.created_templates == []


# --- UpdateTaskTemplate


@pytest.fixture
def stored_template(
    funding_repository: FundingRepositoryFake, stored: Funding, make_task_template: MakeTemplate
) -> TaskTemplate:
    template = make_task_template(
        description="Opis",
        est_hours=EstimatedHours(Decimal("2.00")),
        due_days=DueDays(14),
    )
    funding_repository.templates = [template]
    return template


@pytest.fixture
def update(funding_repository: FundingRepositoryFake, authorizer: Authorizer) -> UpdateTaskTemplateUseCase:
    return UpdateTaskTemplateUseCase(funding_repository, authorizer)


def test_updates_only_sent_template_fields(
    update: UpdateTaskTemplateUseCase,
    funding_repository: FundingRepositoryFake,
    stored_template: TaskTemplate,
    actor: Actor,
) -> None:
    updated = update.execute(
        actor,
        UpdateTaskTemplateCommand(
            organization_id=4,
            funding_id=8,
            task_template_id=5,
            title="  Annual report  ",
            priority=1,
            est_hours=None,
        ),
    )

    expected = replace(stored_template, title="Annual report", priority=Priority(1), est_hours=None)
    assert updated == expected
    assert funding_repository.updated_templates == [(expected,)]
    assert funding_repository.updated_template_fields == [("title", "priority", "est_hours")]


@pytest.mark.parametrize(
    ("changes", "error_type"),
    [
        ({"title": " "}, InvalidTaskTemplateTitleError),
        ({"priority": 0}, InvalidPriorityError),
        ({"est_hours": Decimal("-1")}, InvalidEstimatedHoursError),
        ({"due_days": -3}, InvalidDueDaysError),
    ],
    ids=["blank-title", "priority-out-of-range", "negative-hours", "negative-days"],
)
def test_update_rejects_invalid_values_without_saving(
    update: UpdateTaskTemplateUseCase,
    funding_repository: FundingRepositoryFake,
    stored_template: TaskTemplate,
    actor: Actor,
    changes: dict[str, object],
    error_type: type[Exception],
) -> None:
    command = UpdateTaskTemplateCommand(organization_id=4, funding_id=8, task_template_id=5)

    with pytest.raises(error_type):
        update.execute(actor, replace(command, **changes))  # type: ignore[arg-type]

    assert funding_repository.updated_templates == []


@pytest.mark.parametrize(
    ("funding_id", "task_template_id"), [(8, 99), (9, 5)], ids=["missing", "other-funding"]
)
def test_update_of_missing_template_is_not_found(
    update: UpdateTaskTemplateUseCase,
    funding_repository: FundingRepositoryFake,
    stored_template: TaskTemplate,
    make_funding: Callable[..., Funding],
    actor: Actor,
    funding_id: int,
    task_template_id: int,
) -> None:
    funding_repository.add(make_funding(id=9))

    with pytest.raises(TaskTemplateNotFoundError) as error:
        update.execute(
            actor,
            UpdateTaskTemplateCommand(
                organization_id=4, funding_id=funding_id, task_template_id=task_template_id, title="New"
            ),
        )

    assert error.value.code == "finance.task_template_not_found"
    assert funding_repository.updated_templates == []


def test_update_of_a_template_deleted_in_parallel_is_not_found(
    update: UpdateTaskTemplateUseCase,
    funding_repository: FundingRepositoryFake,
    stored_template: TaskTemplate,
    actor: Actor,
) -> None:
    funding_repository.template_ids_deleted_in_parallel = frozenset({5})

    with pytest.raises(TaskTemplateNotFoundError):
        update.execute(
            actor, UpdateTaskTemplateCommand(organization_id=4, funding_id=8, task_template_id=5, title="New")
        )


def test_update_in_foreign_funding_is_not_found(
    update: UpdateTaskTemplateUseCase,
    funding_repository: FundingRepositoryFake,
    stored_template: TaskTemplate,
    actor: Actor,
) -> None:
    with pytest.raises(FundingNotFoundError):
        update.execute(
            actor, UpdateTaskTemplateCommand(organization_id=5, funding_id=8, task_template_id=5, title="New")
        )

    assert funding_repository.updated_templates == []


@pytest.mark.parametrize("permissions", [without(PermissionEnum.UPDATE_TASK_TEMPLATE)])
def test_update_template_without_permission_is_denied(
    update: UpdateTaskTemplateUseCase,
    funding_repository: FundingRepositoryFake,
    stored_template: TaskTemplate,
    actor: Actor,
) -> None:
    with pytest.raises(AccessDeniedError):
        update.execute(
            actor, UpdateTaskTemplateCommand(organization_id=4, funding_id=8, task_template_id=5, title="New")
        )

    assert funding_repository.updated_templates == []


# --- UpdateTaskTemplates


@pytest.fixture
def update_many(
    funding_repository: FundingRepositoryFake, authorizer: Authorizer
) -> UpdateTaskTemplatesUseCase:
    return UpdateTaskTemplatesUseCase(funding_repository, authorizer)


def test_applies_the_same_change_to_selected_templates(
    update_many: UpdateTaskTemplatesUseCase,
    funding_repository: FundingRepositoryFake,
    stored: Funding,
    make_task_template: MakeTemplate,
    actor: Actor,
) -> None:
    first = make_task_template(id=1, title="Report", due_days=DueDays(7))
    second = make_task_template(id=2, title="Invoice")
    funding_repository.templates = [first, second, make_task_template(id=3, funding_id=9)]

    result = update_many.execute(
        actor,
        UpdateTaskTemplatesCommand(
            organization_id=4,
            funding_id=8,
            task_template_ids=(2, 1, 3, 99),
            priority=5,
            due_days=None,
        ),
    )

    def changed(template: TaskTemplate) -> TaskTemplate:
        return replace(template, priority=Priority(5), due_days=None)

    assert result == UpdateTaskTemplatesResult(
        updated_task_template_ids=(2, 1),
        skipped=(
            SkippedTaskTemplate(3, TaskTemplateSkipReason.TASK_TEMPLATE_NOT_FOUND),
            SkippedTaskTemplate(99, TaskTemplateSkipReason.TASK_TEMPLATE_NOT_FOUND),
        ),
    )
    assert funding_repository.updated_templates == [(changed(second), changed(first))]
    assert funding_repository.updated_template_fields == [("priority", "due_days")]


def test_update_many_skips_a_template_deleted_in_parallel(
    update_many: UpdateTaskTemplatesUseCase,
    funding_repository: FundingRepositoryFake,
    stored: Funding,
    make_task_template: MakeTemplate,
    actor: Actor,
) -> None:
    funding_repository.templates = [make_task_template(id=1), make_task_template(id=2)]
    funding_repository.template_ids_deleted_in_parallel = frozenset({1})

    result = update_many.execute(
        actor,
        UpdateTaskTemplatesCommand(organization_id=4, funding_id=8, task_template_ids=(1, 2), priority=5),
    )

    assert result == UpdateTaskTemplatesResult(
        updated_task_template_ids=(2,),
        skipped=(SkippedTaskTemplate(1, TaskTemplateSkipReason.TASK_TEMPLATE_NOT_FOUND),),
    )


def test_update_many_rejects_a_value_invalid_for_every_template(
    update_many: UpdateTaskTemplatesUseCase,
    funding_repository: FundingRepositoryFake,
    stored_template: TaskTemplate,
    actor: Actor,
) -> None:
    with pytest.raises(InvalidPriorityError):
        update_many.execute(
            actor,
            UpdateTaskTemplatesCommand(organization_id=4, funding_id=8, task_template_ids=(5,), priority=9),
        )

    assert funding_repository.updated_templates == []


@pytest.mark.parametrize(
    ("changes", "error_type"),
    [
        ({"priority": 9}, InvalidPriorityError),
        ({"est_hours": Decimal("0")}, InvalidEstimatedHoursError),
        ({"due_days": -1}, InvalidDueDaysError),
    ],
    ids=["priority-out-of-range", "zero-hours", "negative-days"],
)
def test_update_many_rejects_an_invalid_value_even_when_no_template_is_found(
    update_many: UpdateTaskTemplatesUseCase,
    funding_repository: FundingRepositoryFake,
    stored: Funding,
    actor: Actor,
    changes: dict[str, object],
    error_type: type[Exception],
) -> None:
    command = UpdateTaskTemplatesCommand(organization_id=4, funding_id=8, task_template_ids=(99,))

    with pytest.raises(error_type):
        update_many.execute(actor, replace(command, **changes))  # type: ignore[arg-type]

    assert funding_repository.updated_templates == []


def test_update_many_with_nothing_found_does_not_touch_the_database(
    update_many: UpdateTaskTemplatesUseCase,
    funding_repository: FundingRepositoryFake,
    stored: Funding,
    actor: Actor,
) -> None:
    result = update_many.execute(
        actor,
        UpdateTaskTemplatesCommand(organization_id=4, funding_id=8, task_template_ids=(99,), priority=2),
    )

    assert result.updated_task_template_ids == ()
    assert funding_repository.updated_templates == []


def test_update_many_in_foreign_funding_is_not_found(
    update_many: UpdateTaskTemplatesUseCase,
    funding_repository: FundingRepositoryFake,
    stored_template: TaskTemplate,
    actor: Actor,
) -> None:
    with pytest.raises(FundingNotFoundError):
        update_many.execute(
            actor,
            UpdateTaskTemplatesCommand(organization_id=5, funding_id=8, task_template_ids=(5,), priority=2),
        )

    assert funding_repository.updated_templates == []


@pytest.mark.parametrize("permissions", [without(PermissionEnum.UPDATE_TASK_TEMPLATES)])
def test_update_many_templates_without_permission_is_denied(
    update_many: UpdateTaskTemplatesUseCase,
    funding_repository: FundingRepositoryFake,
    stored_template: TaskTemplate,
    actor: Actor,
) -> None:
    with pytest.raises(AccessDeniedError):
        update_many.execute(
            actor,
            UpdateTaskTemplatesCommand(organization_id=4, funding_id=8, task_template_ids=(5,), priority=2),
        )

    assert funding_repository.updated_templates == []


# --- DeleteTaskTemplates


@pytest.fixture
def delete_many(
    funding_repository: FundingRepositoryFake, authorizer: Authorizer
) -> DeleteTaskTemplatesUseCase:
    return DeleteTaskTemplatesUseCase(funding_repository, authorizer)


def test_deletes_selected_templates_and_reports_skipped(
    delete_many: DeleteTaskTemplatesUseCase,
    funding_repository: FundingRepositoryFake,
    stored: Funding,
    make_task_template: MakeTemplate,
    actor: Actor,
) -> None:
    funding_repository.templates = [
        make_task_template(id=1),
        make_task_template(id=2),
        make_task_template(id=3, funding_id=9),
    ]

    result = delete_many.execute(
        actor, DeleteTaskTemplatesCommand(organization_id=4, funding_id=8, task_template_ids=(2, 1, 3, 99, 2))
    )

    assert result == DeleteTaskTemplatesResult(
        deleted_task_template_ids=(2, 1),
        skipped=(
            SkippedTaskTemplate(3, TaskTemplateSkipReason.TASK_TEMPLATE_NOT_FOUND),
            SkippedTaskTemplate(99, TaskTemplateSkipReason.TASK_TEMPLATE_NOT_FOUND),
        ),
    )
    assert funding_repository.deleted_templates == [(8, (2, 1))]


def test_deletes_a_single_template_as_a_list_of_one(
    delete_many: DeleteTaskTemplatesUseCase,
    funding_repository: FundingRepositoryFake,
    stored_template: TaskTemplate,
    actor: Actor,
) -> None:
    result = delete_many.execute(
        actor, DeleteTaskTemplatesCommand(organization_id=4, funding_id=8, task_template_ids=(5,))
    )

    assert result.deleted_task_template_ids == (5,)
    assert funding_repository.deleted_templates == [(8, (5,))]


def test_delete_with_nothing_found_does_not_touch_the_database(
    delete_many: DeleteTaskTemplatesUseCase,
    funding_repository: FundingRepositoryFake,
    stored: Funding,
    actor: Actor,
) -> None:
    result = delete_many.execute(
        actor, DeleteTaskTemplatesCommand(organization_id=4, funding_id=8, task_template_ids=(99,))
    )

    assert result.deleted_task_template_ids == ()
    assert funding_repository.deleted_templates == []


def test_delete_in_foreign_funding_is_not_found(
    delete_many: DeleteTaskTemplatesUseCase,
    funding_repository: FundingRepositoryFake,
    stored_template: TaskTemplate,
    actor: Actor,
) -> None:
    with pytest.raises(FundingNotFoundError):
        delete_many.execute(
            actor, DeleteTaskTemplatesCommand(organization_id=5, funding_id=8, task_template_ids=(5,))
        )

    assert funding_repository.deleted_templates == []


@pytest.mark.parametrize("permissions", [without(PermissionEnum.DELETE_TASK_TEMPLATES)])
def test_delete_templates_without_permission_is_denied(
    delete_many: DeleteTaskTemplatesUseCase,
    funding_repository: FundingRepositoryFake,
    stored_template: TaskTemplate,
    actor: Actor,
) -> None:
    with pytest.raises(AccessDeniedError):
        delete_many.execute(
            actor, DeleteTaskTemplatesCommand(organization_id=4, funding_id=8, task_template_ids=(5,))
        )

    assert funding_repository.deleted_templates == []
