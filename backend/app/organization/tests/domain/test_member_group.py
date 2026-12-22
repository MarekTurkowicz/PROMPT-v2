import pytest

from app.organization.core.domain.constants import GROUP_NAME_MAX_LENGTH
from app.organization.core.domain.entities.member_group import MemberGroup
from app.organization.core.domain.exceptions import InvalidGroupNameError


def test_strips_the_name() -> None:
    assert MemberGroup(id=None, organization_id=1, name="  Zespół  ").name == "Zespół"


@pytest.mark.parametrize("name", ["", "   ", "a" * (GROUP_NAME_MAX_LENGTH + 1)])
def test_rejects_an_invalid_name(name: str) -> None:
    with pytest.raises(InvalidGroupNameError):
        MemberGroup(id=None, organization_id=1, name=name)
