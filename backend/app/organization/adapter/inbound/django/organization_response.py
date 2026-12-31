from datetime import datetime

from app.organization.core.domain.entities.organization import Organization
from app.organization.core.domain.value_objects.organization_settings import (
    OrganizationSettings,
)


def organization_payload(organization: Organization) -> dict[str, object]:
    return {
        "id": organization.id,
        "name": organization.name,
        "tax_id": None if organization.tax_id is None else organization.tax_id.value,
        "is_active": organization.is_active,
        "created_at": _iso(organization.created_at),
        "modified_at": _iso(organization.modified_at),
        "settings": settings_payload(organization.settings),
    }


def settings_payload(settings: OrganizationSettings) -> dict[str, object]:
    levels = settings.priority_levels
    days = settings.working_days
    return {
        "timezone": settings.timezone,
        "currency": settings.currency,
        "priority_levels": None if levels is None else list(levels),
        "working_days": None if days is None else list(days),
    }


def _iso(value: datetime | None) -> str | None:
    return None if value is None else value.isoformat()
