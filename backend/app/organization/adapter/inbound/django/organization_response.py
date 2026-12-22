from app.organization.core.domain.value_objects.organization_settings import (
    OrganizationSettings,
)


def settings_payload(settings: OrganizationSettings) -> dict[str, object]:
    levels = settings.priority_levels
    days = settings.working_days
    return {
        "timezone": settings.timezone,
        "currency": settings.currency,
        "priority_levels": None if levels is None else list(levels),
        "working_days": None if days is None else list(days),
    }
