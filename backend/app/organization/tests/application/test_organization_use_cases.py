from dataclasses import replace

import pytest

from app.access.core.application.authorizer import Authorizer
from app.access.core.domain.entities.organization_access import OrganizationAccess
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.access.core.domain.exceptions import AccessDeniedError
from app.organization.core.application.get_organization_use_case import GetOrganizationUseCase
from app.organization.core.application.update_organization_settings_use_case import (
    UpdateOrganizationSettingsUseCase,
)
from app.organization.core.application.update_organization_use_case import (
    UpdateOrganizationUseCase,
)
from app.organization.core.domain.entities.organization import Organization
from app.organization.core.domain.exceptions import (
    InvalidOrganizationNameError,
    OrganizationNotFoundError,
    TaxIdDuplicationError,
)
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

ACTOR = Actor(user_id=1, is_superuser=False)
TAX_ID = "5260250274"
OTHER_TAX_ID = "7740001454"


class OrganizationRepositoryFake:
    def __init__(self, organization: Organization | None, taken_tax_ids: set[str] | None = None) -> None:
        self.organization = organization
        self.taken_tax_ids = taken_tax_ids or set()
        self.updated: Organization | None = None
        self.updated_fields: frozenset[str] = frozenset()

    def get_all_ids(self) -> list[int]:
        raise AssertionError

    def exists_by_tax_id(self, tax_id: str) -> bool:
        return tax_id in self.taken_tax_ids

    def get_by_id(self, organization_id: int) -> Organization | None:
        organization = self.organization
        if organization is None or organization.id != organization_id:
            return None
        return organization

    def create_obj(self, organization_entity: Organization) -> Organization:
        raise AssertionError

    def update_obj(self, organization_entity: Organization, fields: frozenset[str]) -> Organization:
        self.updated = organization_entity
        self.updated_fields = fields
        return organization_entity


class AccessRepositoryFake:
    def __init__(self, permissions: frozenset[PermissionEnum]) -> None:
        self.permissions = permissions

    def get_organization_access(self, user_id: int, organization_id: int) -> OrganizationAccess:
        return OrganizationAccess(is_active_member=True, permissions=self.permissions)


def _organization(tax_id: str | None = TAX_ID) -> Organization:
    return Organization(
        id=4,
        name="Acme",
        tax_id=None if tax_id is None else OrganizationTaxId(tax_id),
        is_active=True,
        settings=OrganizationSettings(timezone="Europe/Warsaw", currency="PLN", priority_levels=None),
    )


def _get_use_case(
    organization: Organization | None, permissions: frozenset[PermissionEnum]
) -> GetOrganizationUseCase:
    return GetOrganizationUseCase(
        repository=OrganizationRepositoryFake(organization),
        authorizer=Authorizer(AccessRepositoryFake(permissions)),
    )


def _update_use_case(
    organization: Organization | None,
    permissions: frozenset[PermissionEnum] = frozenset({PermissionEnum.UPDATE_ORGANIZATION}),
    taken_tax_ids: set[str] | None = None,
) -> tuple[UpdateOrganizationUseCase, OrganizationRepositoryFake]:
    repository = OrganizationRepositoryFake(organization, taken_tax_ids)
    use_case = UpdateOrganizationUseCase(
        repository=repository,
        authorizer=Authorizer(AccessRepositoryFake(permissions)),
    )
    return use_case, repository


def test_get_returns_the_organization() -> None:
    organization = _organization()
    use_case = _get_use_case(organization, frozenset({PermissionEnum.GET_ORGANIZATION}))
    assert use_case.execute(ACTOR, GetOrganizationQuery(organization_id=4)) == organization


def test_get_missing_organization_is_not_found() -> None:
    use_case = _get_use_case(None, frozenset({PermissionEnum.GET_ORGANIZATION}))
    with pytest.raises(OrganizationNotFoundError):
        use_case.execute(ACTOR, GetOrganizationQuery(organization_id=4))


def test_get_without_permission_denies_access() -> None:
    use_case = _get_use_case(_organization(), frozenset())
    with pytest.raises(AccessDeniedError):
        use_case.execute(ACTOR, GetOrganizationQuery(organization_id=4))


def test_update_renames_and_keeps_the_tax_id() -> None:
    use_case, repository = _update_use_case(_organization())
    updated = use_case.execute(ACTOR, UpdateOrganizationCommand(organization_id=4, name="  Acme Labs  "))
    assert updated.name == "Acme Labs"
    assert updated.tax_id == OrganizationTaxId(TAX_ID)
    assert updated.settings == _organization().settings
    assert repository.updated == updated
    assert repository.updated_fields == {"name"}


def test_update_changes_the_tax_id() -> None:
    use_case, _ = _update_use_case(_organization())
    updated = use_case.execute(ACTOR, UpdateOrganizationCommand(organization_id=4, tax_id=OTHER_TAX_ID))
    assert updated.tax_id == OrganizationTaxId(OTHER_TAX_ID)
    assert updated.name == "Acme"


def test_update_clears_the_tax_id() -> None:
    use_case, repository = _update_use_case(_organization())
    updated = use_case.execute(ACTOR, UpdateOrganizationCommand(organization_id=4, tax_id=None))
    assert updated.tax_id is None
    assert repository.updated_fields == {"tax_id"}


def test_update_with_its_own_tax_id_is_not_a_duplicate() -> None:
    use_case, repository = _update_use_case(_organization(), taken_tax_ids={TAX_ID})
    use_case.execute(ACTOR, UpdateOrganizationCommand(organization_id=4, tax_id=TAX_ID))
    assert repository.updated is not None


def test_update_rejects_a_tax_id_of_another_organization() -> None:
    use_case, repository = _update_use_case(_organization(), taken_tax_ids={OTHER_TAX_ID})
    with pytest.raises(TaxIdDuplicationError):
        use_case.execute(ACTOR, UpdateOrganizationCommand(organization_id=4, tax_id=OTHER_TAX_ID))
    assert repository.updated is None


def test_update_rejects_a_blank_name() -> None:
    use_case, repository = _update_use_case(_organization())
    with pytest.raises(InvalidOrganizationNameError):
        use_case.execute(ACTOR, UpdateOrganizationCommand(organization_id=4, name="   "))
    assert repository.updated is None


def test_update_missing_organization_is_not_found() -> None:
    use_case, _ = _update_use_case(None)
    with pytest.raises(OrganizationNotFoundError):
        use_case.execute(ACTOR, UpdateOrganizationCommand(organization_id=4, name="Acme"))


def test_update_without_permission_denies_access() -> None:
    use_case, repository = _update_use_case(_organization(), permissions=frozenset())
    with pytest.raises(AccessDeniedError):
        use_case.execute(ACTOR, UpdateOrganizationCommand(organization_id=4, name="Acme"))
    assert repository.updated is None


def _settings_use_case(organization: Organization) -> UpdateOrganizationSettingsUseCase:
    return UpdateOrganizationSettingsUseCase(
        repository=OrganizationRepositoryFake(organization),
        authorizer=Authorizer(AccessRepositoryFake(frozenset({PermissionEnum.UPDATE_ORGANIZATION_SETTINGS}))),
    )


def test_update_settings_sets_the_working_days() -> None:
    use_case = _settings_use_case(_organization())
    command = UpdateOrganizationSettingsCommand(organization_id=4, working_days=[1, 2, 3, 4])
    updated = use_case.execute(ACTOR, command)
    assert updated.settings.working_days == (1, 2, 3, 4)
    assert updated.settings.timezone == "Europe/Warsaw"


def test_update_settings_keeps_the_working_days_when_not_sent() -> None:
    settings = replace(_organization().settings, working_days=(1, 2, 3, 4, 5))
    organization = replace(_organization(), settings=settings)
    use_case = _settings_use_case(organization)
    updated = use_case.execute(ACTOR, UpdateOrganizationSettingsCommand(organization_id=4, currency="EUR"))
    assert updated.settings.working_days == (1, 2, 3, 4, 5)
    assert updated.settings.currency == "EUR"
