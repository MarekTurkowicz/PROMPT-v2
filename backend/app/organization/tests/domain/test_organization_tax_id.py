import pytest

from app.organization.core.domain.exceptions import InvalidTaxIdError
from app.organization.core.domain.value_objects.organization_tax_id import (
    OrganizationTaxId,
)


def test_normalizes_separators() -> None:
    assert OrganizationTaxId("526-025-02-74").value == "5260250274"


FULLWIDTH_TAX_ID = "".join(chr(0xFF10 + int(digit)) for digit in "5260250274")
ARABIC_INDIC_TAX_ID = "".join(chr(0x0660 + int(digit)) for digit in "5260250274")


@pytest.mark.parametrize("value", [FULLWIDTH_TAX_ID, ARABIC_INDIC_TAX_ID])
def test_rejects_digits_outside_ascii(value: str) -> None:
    with pytest.raises(InvalidTaxIdError):
        OrganizationTaxId(value)
