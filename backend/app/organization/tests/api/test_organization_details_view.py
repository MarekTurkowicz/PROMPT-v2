from datetime import UTC, datetime

import pytest
from rest_framework import status
from rest_framework.response import Response
from rest_framework.test import APIRequestFactory, force_authenticate

from app.organization.adapter.inbound.django.organization_details_view import (
    OrganizationDetailsView,
)
from app.organization.adapter.inbound.django.organization_settings_view import (
    OrganizationSettingsView,
)
from app.organization.core.domain.entities.organization import Organization
from app.organization.core.domain.value_objects.organization_settings import (
    OrganizationSettings,
)
from app.organization.core.domain.value_objects.organization_tax_id import (
    OrganizationTaxId,
)
from app.organization.core.ports.api.commands.update_organization_command import (
    UpdateOrganizationCommand,
)
from app.organization.core.ports.api.commands.update_organization_settings_command import (
    UpdateOrganizationSettingsCommand,
)
from app.organization.core.ports.api.queries.get_organization_query import GetOrganizationQuery
from app.shared.core.ports.api.actor import Actor
from app.shared.core.ports.api.unset import UNSET

URL = "/api/organization/4/"


class AuthenticatedUser:
    is_authenticated = True
    pk = 7
    is_superuser = False


ORGANIZATION = Organization(
    id=4,
    name="Acme",
    tax_id=OrganizationTaxId("5260250274"),
    is_active=True,
    created_at=datetime(2026, 1, 2, 8, 30, tzinfo=UTC),
    modified_at=None,
    settings=OrganizationSettings(
        timezone="Europe/Warsaw", currency="PLN", priority_levels=["Low", "Mid", "High"]
    ),
)

PAYLOAD = {
    "id": 4,
    "name": "Acme",
    "tax_id": "5260250274",
    "is_active": True,
    "created_at": "2026-01-02T08:30:00+00:00",
    "modified_at": None,
    "settings": {
        "timezone": "Europe/Warsaw",
        "currency": "PLN",
        "priority_levels": ["Low", "Mid", "High"],
        "working_days": None,
    },
}


class GetOrganizationFake:
    def __init__(self) -> None:
        self.actor: Actor | None = None
        self.query: GetOrganizationQuery | None = None

    def execute(self, actor: Actor, query: GetOrganizationQuery) -> Organization:
        self.actor = actor
        self.query = query
        return ORGANIZATION


class UpdateOrganizationFake:
    def __init__(self) -> None:
        self.command: UpdateOrganizationCommand | None = None

    def execute(self, actor: Actor, command: UpdateOrganizationCommand) -> Organization:
        self.command = command
        return ORGANIZATION


def _patch(body: dict[str, object], authenticated: bool = True) -> tuple[Response, UpdateOrganizationFake]:
    fake = UpdateOrganizationFake()
    view = OrganizationDetailsView.as_view(update_organization=fake)
    request = APIRequestFactory().patch(URL, body, format="json")
    if authenticated:
        force_authenticate(request, user=AuthenticatedUser())
    response = view(request, organization_id=4)
    assert isinstance(response, Response)
    return response, fake


def test_get_returns_the_organization() -> None:
    fake = GetOrganizationFake()
    view = OrganizationDetailsView.as_view(get_organization=fake)
    request = APIRequestFactory().get(URL)
    force_authenticate(request, user=AuthenticatedUser())
    response = view(request, organization_id=4)
    assert isinstance(response, Response)
    assert response.status_code == status.HTTP_200_OK
    assert response.data == PAYLOAD
    assert fake.actor == Actor(user_id=7, is_superuser=False)
    assert fake.query == GetOrganizationQuery(organization_id=4)


def test_get_requires_authentication() -> None:
    fake = GetOrganizationFake()
    view = OrganizationDetailsView.as_view(get_organization=fake)
    response = view(APIRequestFactory().get(URL), organization_id=4)
    assert isinstance(response, Response)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert fake.query is None


def test_patch_sends_only_the_given_fields() -> None:
    response, fake = _patch({"name": "Acme Labs"})
    assert response.status_code == status.HTTP_200_OK
    assert response.data == PAYLOAD
    assert fake.command == UpdateOrganizationCommand(organization_id=4, name="Acme Labs", tax_id=UNSET)


def test_patch_turns_a_blank_tax_id_into_none() -> None:
    _, fake = _patch({"tax_id": "  "})
    assert fake.command == UpdateOrganizationCommand(organization_id=4, tax_id=None)


@pytest.mark.parametrize("body", [{}, {"name": ""}])
def test_patch_rejects_an_invalid_body(body: dict[str, object]) -> None:
    response, fake = _patch(body)
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert fake.command is None


def test_patch_requires_authentication() -> None:
    response, fake = _patch({"name": "Acme Labs"}, authenticated=False)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert fake.command is None


class InvalidSettingsFake:
    def execute(self, actor: Actor, command: UpdateOrganizationSettingsCommand) -> Organization:
        OrganizationSettings(None, None, None, working_days=[0])
        raise AssertionError


def test_invalid_settings_return_bad_request() -> None:
    view = OrganizationSettingsView.as_view(update_organization_settings=InvalidSettingsFake())
    request = APIRequestFactory().patch("/api/organization/4/settings/", {"working_days": [0]}, format="json")
    force_authenticate(request, user=AuthenticatedUser())
    response = view(request, organization_id=4)
    assert isinstance(response, Response)
    response.render()
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.data["code"] == "organization.invalid_organization_settings_state"
