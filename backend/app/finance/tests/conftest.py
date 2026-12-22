from collections.abc import Callable
from dataclasses import replace
from datetime import datetime
from decimal import Decimal
from typing import Any

import pytest
from rest_framework.response import Response
from rest_framework.test import APIRequestFactory, force_authenticate

from app.access.adapter.outbound.relational_db.models.user import User
from app.access.core.application.authorizer import Authorizer
from app.access.core.domain.entities.organization_access import OrganizationAccess
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.finance.adapter.outbound.relational_db.models.funding import Funding as FundingModel
from app.finance.adapter.outbound.relational_db.models.project_funding import ProjectFunding
from app.finance.core.domain.entities.funding import Funding
from app.finance.core.domain.entities.task_template import TaskTemplate
from app.finance.core.domain.enums.funding_type import FundingType
from app.finance.tests.fakes import AccessRepositoryFake, FundingRepositoryFake, OrganizationRepositoryFake
from app.organization.adapter.outbound.relational_db.models.organization import (
    Organization as OrganizationModel,
)
from app.organization.adapter.outbound.relational_db.models.organization_member import (
    OrganizationMember,
)
from app.organization.core.domain.entities.organization import Organization
from app.organization.core.domain.value_objects.organization_settings import OrganizationSettings
from app.project.adapter.outbound.relational_db.models.project import Project
from app.project.core.domain.enums.status_category import StatusCategory
from app.shared.core.ports.api.actor import Actor
from app.task.adapter.outbound.relational_db.models.task_status import TaskStatus
from app.task.core.domain.value_objects.priority import Priority

ORGANIZATION_ID = 4
FUNDING_ID = 8
USER_ID = 4

# --- domain data


@pytest.fixture
def make_funding() -> Callable[..., Funding]:
    def factory(**overrides: Any) -> Funding:
        funding = Funding(
            id=FUNDING_ID,
            organization_id=ORGANIZATION_ID,
            type=FundingType.GRANT,
            name="Culture grant",
            amount_total=Decimal("30000.00"),
        )
        return replace(funding, **overrides)

    return factory


@pytest.fixture
def funding(make_funding: Callable[..., Funding]) -> Funding:
    return make_funding()


@pytest.fixture
def make_task_template() -> Callable[..., TaskTemplate]:
    def factory(**overrides: Any) -> TaskTemplate:
        template = TaskTemplate(
            id=5,
            funding_id=FUNDING_ID,
            title="Final report",
            default_priority=Priority(3),
        )
        return replace(template, **overrides)

    return factory


@pytest.fixture
def organization() -> Organization:
    return Organization(
        id=ORGANIZATION_ID,
        name="Acme",
        tax_id=None,
        is_active=True,
        settings=OrganizationSettings(None, None, None),
    )


# --- use cases


@pytest.fixture
def actor() -> Actor:
    return Actor(user_id=1, is_superuser=False)


@pytest.fixture
def superuser() -> Actor:
    return Actor(user_id=1, is_superuser=True)


@pytest.fixture
def permissions() -> frozenset[PermissionEnum]:
    """Overridden per test module or with parametrize; empty means the member has no permission."""
    return frozenset()


@pytest.fixture
def authorizer(permissions: frozenset[PermissionEnum]) -> Authorizer:
    access = OrganizationAccess(is_active_member=True, permissions=permissions)
    return Authorizer(AccessRepositoryFake(access))


@pytest.fixture
def funding_repository() -> FundingRepositoryFake:
    return FundingRepositoryFake()


@pytest.fixture
def organization_repository(organization: Organization) -> OrganizationRepositoryFake:
    return OrganizationRepositoryFake(organization)


# --- API views


class AuthenticatedUser:
    is_authenticated = True
    pk = USER_ID
    is_superuser = False


@pytest.fixture
def api_user() -> AuthenticatedUser:
    return AuthenticatedUser()


@pytest.fixture
def call_view(api_user: AuthenticatedUser) -> Callable[..., Response]:
    """Calls a view the way the router does; `authenticated=False` sends the request without a login."""

    def call(
        view: Callable[..., Any],
        method: str,
        url: str,
        *,
        body: dict[str, object] | None = None,
        authenticated: bool = True,
        **url_kwargs: int,
    ) -> Response:
        factory = APIRequestFactory()
        request = (
            getattr(factory, method)(url, body, format="json")
            if body is not None
            else getattr(factory, method)(url)
        )
        if authenticated:
            force_authenticate(request, user=api_user)  # type: ignore[arg-type]
        response = view(request, **url_kwargs)
        assert isinstance(response, Response)
        return response

    return call


# --- database


@pytest.fixture
def organization_model(db: None) -> OrganizationModel:
    return OrganizationModel.objects.create(name="Acme")


@pytest.fixture
def other_organization_model(db: None) -> OrganizationModel:
    return OrganizationModel.objects.create(name="Other")


@pytest.fixture
def create_funding_model(db: None) -> Callable[..., FundingModel]:
    def create(organization: OrganizationModel | None, name: str, **fields: Any) -> FundingModel:
        return FundingModel.objects.create(
            organization=organization,
            name=name,
            amount_total=Decimal("1000.00"),
            **fields,
        )

    return create


@pytest.fixture
def task_status_model(organization_model: OrganizationModel) -> TaskStatus:
    return TaskStatus.objects.create(
        organization=organization_model, category=StatusCategory.TODO.value, name="To do"
    )


@pytest.fixture
def attach_to_project(db: None) -> Callable[..., ProjectFunding]:
    def attach(funding: FundingModel, detached_at: datetime | None = None) -> ProjectFunding:
        organization = funding.organization
        assert organization is not None
        user = User.objects.create_user(email=f"owner{funding.pk}@example.com", password="secret-pass")
        owner = OrganizationMember.objects.create(organization=organization, user=user)
        project = Project.objects.create(organization=organization, owner=owner, name="Festival")
        return ProjectFunding.objects.create(project=project, funding=funding, detached_at=detached_at)

    return attach
