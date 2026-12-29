import pytest
from django.core.exceptions import ImproperlyConfigured

from app.access.core.application.without_permission import without_permission
from app.dependencies_container import DependenciesContainer


class UndeclaredUseCase:
    def execute(self) -> None: ...


class ExemptUseCase:
    @without_permission("It is only an example.")
    def execute(self) -> None: ...


@pytest.fixture
def container() -> DependenciesContainer:
    return DependenciesContainer()


def test_the_container_refuses_a_use_case_that_declares_nothing(container: DependenciesContainer) -> None:
    container.example = UndeclaredUseCase()  # type: ignore[attr-defined]

    with pytest.raises(ImproperlyConfigured, match="example"):
        container._verify_authorization()


def test_the_container_accepts_a_use_case_declared_without_permission(
    container: DependenciesContainer,
) -> None:
    container.example = ExemptUseCase()  # type: ignore[attr-defined]

    container._verify_authorization()
