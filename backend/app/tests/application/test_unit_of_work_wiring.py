from collections.abc import Callable

import pytest

from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.access.core.domain.exceptions import AccessDeniedError
from app.dependencies_container import RELATIONAL_DB_REPOSITORIES, DependenciesContainer
from app.shared.core.application.read_only import is_read_only, read_only
from app.shared.core.ports.api.actor import Actor
from app.shared.core.ports.spi.unit_of_work import UnitOfWork

SUPERUSER = Actor(user_id=1, is_superuser=True)


class RecordingUnitOfWork(UnitOfWork):
    def __init__(self) -> None:
        self.running = False
        self.runs = 0

    def run[ResultT](self, work: Callable[[], ResultT]) -> ResultT:
        self.runs += 1
        self.running = True
        try:
            return work()
        finally:
            self.running = False


class FakeUseCase:
    def __init__(self, authorizer: Authorizer, unit_of_work: RecordingUnitOfWork) -> None:
        self._authorizer = authorizer
        self._unit_of_work = unit_of_work


class FakeWriteUseCase(FakeUseCase):
    @requires_permission(PermissionEnum.CREATE_PROJECT)
    def execute(self, actor: Actor, command: object) -> bool:
        return self._unit_of_work.running


class FakeReadUseCase(FakeUseCase):
    @read_only
    @requires_permission(PermissionEnum.GET_PROJECT_LIST)
    def execute(self, actor: Actor, query: object) -> bool:
        return self._unit_of_work.running


class ContainerWithFakes(DependenciesContainer):
    fake_write: FakeWriteUseCase
    fake_read: FakeReadUseCase

    def _build(self) -> None:
        super()._build()
        self.fake_write = FakeWriteUseCase(self.authorizer, self.repositories[UnitOfWork])
        self.fake_read = FakeReadUseCase(self.authorizer, self.repositories[UnitOfWork])


@pytest.fixture
def container(monkeypatch: pytest.MonkeyPatch) -> ContainerWithFakes:
    monkeypatch.setitem(RELATIONAL_DB_REPOSITORIES, UnitOfWork, RecordingUnitOfWork)
    return ContainerWithFakes()


def test_registered_write_use_case_runs_in_a_unit_of_work(container: ContainerWithFakes) -> None:
    assert container.fake_write.execute(SUPERUSER, object()) is True
    assert container.repositories[UnitOfWork].runs == 1


def test_read_only_use_case_runs_without_a_unit_of_work(container: ContainerWithFakes) -> None:
    assert container.fake_read.execute(SUPERUSER, object()) is False
    assert container.repositories[UnitOfWork].runs == 0


@pytest.mark.parametrize("name", ["fake_write", "fake_read"])
def test_permission_is_still_checked(container: ContainerWithFakes, name: str) -> None:
    with pytest.raises(AccessDeniedError):
        getattr(container, name).execute(Actor(user_id=2, is_superuser=False), object())


def test_every_use_case_is_a_known_write_or_read(container: ContainerWithFakes) -> None:
    use_cases = {
        name: dependency.execute
        for name, dependency in vars(container).items()
        if hasattr(dependency, "execute") and not name.startswith("fake_")
    }

    assert {name for name, execute in use_cases.items() if is_read_only(execute)} == {
        "get_activity_list",
        "get_comment_list",
        "get_notification_list",
        "get_organization_member_list",
        "get_organization_project_list",
        "get_organization_task_list",
        "get_unread_notification_count",
    }
    assert {name for name, execute in use_cases.items() if not is_read_only(execute)} == {
        "add_organization_member",
        "create_comment",
        "create_notification",
        "create_organization",
        "create_project",
        "delete_comment",
        "mark_all_notifications_as_read",
        "mark_notifications",
        "update_comment",
        "update_organization_settings",
    }
