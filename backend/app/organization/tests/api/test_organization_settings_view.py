from typing import Any

import pytest
from rest_framework import status
from rest_framework.response import Response
from rest_framework.test import APIRequestFactory, force_authenticate

from app.organization.adapter.inbound.django.organization_settings_view import (
    OrganizationSettingsView,
)
from app.organization.core.domain.constants import CONTACT_NAME_MAX_LENGTH
from app.organization.core.domain.entities.organization import Organization
from app.organization.core.domain.value_objects.organization_contacts import (
    ContactPerson,
    OrganizationContacts,
)
from app.organization.core.domain.value_objects.organization_settings import (
    OrganizationSettings,
)
from app.organization.core.ports.api.commands.update_organization_settings_command import (
    UpdateOrganizationSettingsCommand,
)
from app.shared.core.ports.api.actor import Actor
from app.shared.core.ports.api.unset import UNSET


class AuthenticatedUser:
    is_authenticated = True
    pk = 7
    is_superuser = False


class UpdateSettingsFake:
    def __init__(self) -> None:
        self.command: UpdateOrganizationSettingsCommand | None = None

    def execute(self, actor: Actor, command: UpdateOrganizationSettingsCommand) -> Organization:
        self.command = command
        contacts = command.contacts if isinstance(command.contacts, OrganizationContacts) else None
        settings = OrganizationSettings(None, None, None, contacts or OrganizationContacts())
        return Organization(id=4, name="Acme", tax_id=None, is_active=True, settings=settings)


def _patch(body: dict[str, Any]) -> tuple[Response, UpdateSettingsFake]:
    fake = UpdateSettingsFake()
    view = OrganizationSettingsView.as_view(update_organization_settings=fake)
    request = APIRequestFactory().patch("/api/organization/4/settings/", body, format="json")
    force_authenticate(request, user=AuthenticatedUser())
    response = view(request, organization_id=4)
    assert isinstance(response, Response)
    response.render()
    return response, fake


def test_saves_and_returns_the_contacts() -> None:
    response, fake = _patch(
        {
            "contacts": {
                "main": {"name": " Jan Nowak ", "email": "Jan@Acme.pl", "phone": ""},
                "billing": {"name": "", "email": None},
            }
        }
    )
    main = ContactPerson(name="Jan Nowak", email="jan@acme.pl")
    assert fake.command is not None
    assert fake.command.contacts == OrganizationContacts(main=main)
    assert response.status_code == status.HTTP_200_OK
    assert response.data["contacts"] == {
        "main": {"name": "Jan Nowak", "email": "jan@acme.pl", "phone": None},
        "billing": None,
        "technical": None,
    }


def test_null_clears_the_contacts() -> None:
    _, fake = _patch({"contacts": None})
    assert fake.command is not None
    assert fake.command.contacts == OrganizationContacts()


def test_missing_contacts_are_left_unset() -> None:
    _, fake = _patch({"currency": "PLN"})
    assert fake.command is not None
    assert fake.command.contacts is UNSET


@pytest.mark.parametrize(
    "person",
    [{"email": "not-an-email"}, {"name": "a" * (CONTACT_NAME_MAX_LENGTH + 1)}],
)
def test_invalid_contact_is_a_bad_request(person: dict[str, str]) -> None:
    response, _ = _patch({"contacts": {"technical": person}})
    assert response.status_code == status.HTTP_400_BAD_REQUEST
