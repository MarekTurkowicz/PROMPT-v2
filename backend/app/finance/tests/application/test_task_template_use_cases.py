from collections.abc import Callable

import pytest

from app.access.core.application.authorizer import Authorizer
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.access.core.domain.exceptions import AccessDeniedError
from app.finance.core.application.get_task_template_list_use_case import GetTaskTemplateListUseCase
from app.finance.core.domain.entities.funding import Funding
from app.finance.core.domain.entities.task_template import TaskTemplate
from app.finance.core.domain.exceptions import FundingNotFoundError
from app.finance.core.ports.api.queries.get_task_template_list_query import GetTaskTemplateListQuery
from app.finance.tests.fakes import FundingRepositoryFake
from app.shared.core.ports.api.actor import Actor

MakeTemplate = Callable[..., TaskTemplate]

ALL_TEMPLATE_PERMISSIONS = frozenset({PermissionEnum.GET_TASK_TEMPLATE_LIST})


@pytest.fixture
def permissions() -> frozenset[PermissionEnum]:
    return ALL_TEMPLATE_PERMISSIONS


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


@pytest.mark.parametrize("permissions", [frozenset({PermissionEnum.GET_FUNDING})])
def test_list_without_permission_is_denied(
    get_list: GetTaskTemplateListUseCase,
    funding_repository: FundingRepositoryFake,
    funding: Funding,
    actor: Actor,
) -> None:
    funding_repository.add(funding)

    with pytest.raises(AccessDeniedError):
        get_list.execute(actor, GetTaskTemplateListQuery(organization_id=4, funding_id=8))
