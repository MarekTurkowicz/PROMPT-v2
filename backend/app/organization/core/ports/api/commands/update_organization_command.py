from dataclasses import dataclass

from app.shared.core.ports.api.unset import UNSET, Unset


@dataclass(frozen=True, slots=True)
class UpdateOrganizationCommand:
    organization_id: int
    name: str | Unset = UNSET
    tax_id: str | None | Unset = UNSET
