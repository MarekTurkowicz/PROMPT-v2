import re
from dataclasses import dataclass

from app.organization.core.domain.constants import POLISH_TAX_ID_WEIGHTS
from app.organization.core.domain.exceptions import InvalidTaxIdError


@dataclass(frozen=True, slots=True)
class OrganizationTaxId:
    value: str
    # Do przyszłego rozwoju ;)
    country_code: str | None = None

    def __post_init__(self) -> None:
        if self.country_code is None or self.country_code == "PL":
            self._validate_pl_tax_id()

    def _validate_pl_tax_id(self) -> None:
        normalized = re.sub(r"[\s-]", "", self.value)

        if not re.fullmatch(r"[0-9]{10}", normalized):
            raise InvalidTaxIdError(self.value, "Invalid tax_id format")

        checksum = (
            sum(
                int(digit) * weight
                for digit, weight in zip(normalized[:9], POLISH_TAX_ID_WEIGHTS, strict=True)
            )
            % 11
        )

        if checksum == 10 or checksum != int(normalized[9]):
            raise InvalidTaxIdError(self.value, "Invalid tax_id checksum")

        object.__setattr__(self, "value", normalized)

    def __str__(self) -> str:
        return self.value
