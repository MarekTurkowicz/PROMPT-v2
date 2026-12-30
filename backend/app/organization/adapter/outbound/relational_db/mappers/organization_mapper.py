from dataclasses import asdict
from typing import Any

from app.organization.adapter.outbound.relational_db.models.organization import (
    Organization as OrganizationModel,
)
from app.organization.core.domain.entities.organization import (
    Organization as OrganizationEntity,
)
from app.organization.core.domain.exceptions import (
    InvalidOrganizationSettingsDataError,
)
from app.organization.core.domain.value_objects.organization_contacts import (
    ContactPerson,
    OrganizationContacts,
)
from app.organization.core.domain.value_objects.organization_settings import (
    OrganizationSettings,
)
from app.organization.core.domain.value_objects.organization_tax_id import (
    OrganizationTaxId,
)
from app.shared.core.ports.spi.db.base_mapper import BaseMapper


class OrganizationMapper(BaseMapper[OrganizationModel, OrganizationEntity]):
    @staticmethod
    def to_entity(model: OrganizationModel) -> OrganizationEntity:
        return OrganizationEntity(
            id=model.pk,
            name=model.name,
            tax_id=OrganizationTaxId(model.tax_id) if model.tax_id else None,
            is_active=model.is_active,
            settings=OrganizationMapper._settings_to_entity(model.settings),
            created_at=model.created_at,
            modified_at=model.modified_at,
        )

    @staticmethod
    def to_model(entity: OrganizationEntity) -> OrganizationModel:
        model = OrganizationModel(
            name=entity.name,
            tax_id=None if entity.tax_id is None else entity.tax_id.value,
            is_active=entity.is_active,
            settings=OrganizationMapper._settings_to_model(entity.settings),
        )
        if entity.id is not None:
            model.pk = entity.id
        if entity.created_at is not None:
            model.created_at = entity.created_at
        if entity.modified_at is not None:
            model.modified_at = entity.modified_at
        return model

    # TODO typowanie
    @staticmethod
    def _settings_to_entity(raw: Any) -> OrganizationSettings:
        if not raw:
            return OrganizationSettings(None, None, None)
        if not isinstance(raw, dict):
            raise InvalidOrganizationSettingsDataError(
                raw, "Organization settings must be a JSON object/dict."
            )

        levels = raw.get("priority_levels")
        if levels is not None and not isinstance(levels, (list, tuple)):
            raise InvalidOrganizationSettingsDataError(raw, "priority_levels are in incorrect format")

        timezone = raw.get("timezone")
        currency = raw.get("currency")
        return OrganizationSettings(
            timezone=str(timezone) if timezone else None,
            currency=str(currency) if currency else None,
            priority_levels=levels,
            contacts=OrganizationMapper._contacts_to_entity(raw),
        )

    @staticmethod
    def _contacts_to_entity(raw: dict[str, Any]) -> OrganizationContacts:
        contacts = raw.get("contacts") or {}
        if not isinstance(contacts, dict):
            raise InvalidOrganizationSettingsDataError(raw, "contacts are in incorrect format")

        slots: dict[str, ContactPerson] = {}
        for slot in ("main", "billing", "technical"):
            person = contacts.get(slot)
            if person is None:
                continue
            if not isinstance(person, dict) or not all(
                isinstance(value, str | None) for value in person.values()
            ):
                raise InvalidOrganizationSettingsDataError(raw, "contacts are in incorrect format")
            slots[slot] = ContactPerson(person.get("name"), person.get("email"), person.get("phone"))
        return OrganizationContacts(**slots)

    # TODO typowanie
    @staticmethod
    def _settings_to_model(settings: OrganizationSettings) -> dict[str, Any]:
        return {
            "timezone": settings.timezone,
            "currency": settings.currency,
            "priority_levels": settings.priority_levels,
            "contacts": asdict(settings.contacts),
        }
