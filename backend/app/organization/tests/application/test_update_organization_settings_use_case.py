from dataclasses import replace

import pytest

from app.access.core.application.authorizer import Authorizer
from app.access.core.domain.entities.organization_access import OrganizationAccess
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.access.core.domain.exceptions import AccessDeniedError
from app.organization.core.application.update_organization_settings_use_case import (
    UpdateOrganizationSettingsUseCase,
)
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
from app.organization.tests.fakes import AccessRepositoryFake, OrganizationRepositoryFake
from app.shared.core.ports.api.actor import Actor

ACTOR = Actor(user_id=7, is_superuser=False)
CONTACTS = OrganizationContacts(main=ContactPerson(name="Jan Nowak", email="jan@acme.pl"))
ORGANIZATION = Organization(
    id=4,
    name="Acme",
    tax_id=None,
    is_active=True,
    settings=OrganizationSettings("Europe/Warsaw", "PLN", None, contacts=CONTACTS),
)


class SavingRepositoryFake(OrganizationRepositoryFake):
    def update_obj(self, organization_entity: Organization) -> Organization:
        self.organization = organization_entity
        return organization_entity


def _use_case(*permissions: PermissionEnum) -> UpdateOrganizationSettingsUseCase:
    access = OrganizationAccess(is_active_member=True, permissions=frozenset(permissions))
    return UpdateOrganizationSettingsUseCase(
        SavingRepositoryFake(ORGANIZATION), Authorizer(AccessRepositoryFake(access))
    )


def _update(command: UpdateOrganizationSettingsCommand) -> Organization:
    return _use_case(PermissionEnum.UPDATE_ORGANIZATION_SETTINGS).execute(ACTOR, command)


def test_update_without_contacts_keeps_the_stored_ones() -> None:
    updated = _update(UpdateOrganizationSettingsCommand(organization_id=4, currency="EUR"))
    assert updated.settings == replace(ORGANIZATION.settings, currency="EUR")


def test_update_replaces_the_contacts() -> None:
    contacts = OrganizationContacts(billing=ContactPerson(phone="123"))
    updated = _update(UpdateOrganizationSettingsCommand(organization_id=4, contacts=contacts))
    assert updated.settings == replace(ORGANIZATION.settings, contacts=contacts)


def test_update_needs_the_settings_permission() -> None:
    command = UpdateOrganizationSettingsCommand(organization_id=4, contacts=OrganizationContacts())
    with pytest.raises(AccessDeniedError):
        _use_case().execute(ACTOR, command)
