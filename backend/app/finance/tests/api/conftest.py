import pytest

from app.finance.tests.api.support import UseCaseFake


@pytest.fixture
def use_case() -> UseCaseFake:
    return UseCaseFake()
