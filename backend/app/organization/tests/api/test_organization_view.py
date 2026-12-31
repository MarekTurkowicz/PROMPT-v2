import json
from collections.abc import Callable
from dataclasses import replace
from datetime import UTC, datetime

import pytest
from rest_framework import status
from rest_framework.response import Response
from rest_framework.test import APIRequestFactory, force_authenticate

from app.organization.adapter.inbound.django.organization_view import OrganizationView
from app.organization.core.domain.entities.organization import Organization
from app.organization.core.domain.value_objects.organization_settings import OrganizationSettings
from app.organization.core.domain.value_objects.organization_tax_id import OrganizationTaxId
from app.organization.core.ports.api.commands.create_organization_command import CreateOrganizationCommand
from app.shared.core.ports.api.actor import Actor


class AuthenticatedUser:
    is_authenticated = True
    pk = 7
    is_superuser = False


class CreateOrganizationFake:
    def __init__(self, organization: Organization) -> None:
        self.organization = organization
        self.command: CreateOrganizationCommand | None = None

    def execute(self, actor: Actor, command: CreateOrganizationCommand) -> Organization:
        self.command = command
        return self.organization


@pytest.fixture
def create_organization() -> CreateOrganizationFake:
    return CreateOrganizationFake(
        Organization(
            id=4,
            name="Acme",
            tax_id=OrganizationTaxId("5260250274"),
            is_active=True,
            created_at=datetime(2026, 1, 2, 8, 30, tzinfo=UTC),
            settings=OrganizationSettings(timezone="Europe/Warsaw", currency="PLN", priority_levels=None),
        )
    )


@pytest.fixture
def post(create_organization: CreateOrganizationFake) -> Callable[[dict[str, object]], Response]:
    def send(body: dict[str, object]) -> Response:
        request = APIRequestFactory().post("/api/organization/", body, format="json")
        force_authenticate(request, user=AuthenticatedUser())
        response = OrganizationView.as_view(create_organization=create_organization)(request)
        assert isinstance(response, Response)
        return response

    return send


@pytest.mark.parametrize(
    ("tax_id", "expected"), [(OrganizationTaxId("5260250274"), "5260250274"), (None, None)]
)
def test_create_returns_the_new_organization(
    create_organization: CreateOrganizationFake,
    post: Callable[[dict[str, object]], Response],
    tax_id: OrganizationTaxId | None,
    expected: str | None,
) -> None:
    create_organization.organization = replace(create_organization.organization, tax_id=tax_id)

    response = post({"name": "Acme", "tax_id": expected})

    assert response.status_code == status.HTTP_201_CREATED
    # The view alone does not serialize the body, only rendering it does.
    assert json.loads(response.rendered_content) == {
        "id": 4,
        "name": "Acme",
        "tax_id": expected,
        "is_active": True,
        "created_at": "2026-01-02T08:30:00+00:00",
        "modified_at": None,
        "settings": {
            "timezone": "Europe/Warsaw",
            "currency": "PLN",
            "priority_levels": None,
            "working_days": None,
        },
    }
    assert create_organization.command == CreateOrganizationCommand(name="Acme", tax_id=expected)
