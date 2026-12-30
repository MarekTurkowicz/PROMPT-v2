from dataclasses import replace
from datetime import date

from app.access.core.domain.entities.organization_access import OrganizationAccess
from app.organization.core.domain.entities.organization import Organization
from app.organization.core.domain.entities.organization_member import OrganizationMember
from app.organization.core.domain.enums.member_status import MemberStatus
from app.organization.core.domain.member_list import MemberListItem
from app.project.core.domain.entities.project import Project
from app.shared.core.domain.entity_list_page import EntityListPage
from app.shared.core.domain.value_objects.position import Position
from app.task.core.domain.entities.task import Task
from app.task.core.domain.entities.task_status import TaskStatus


class AccessRepositoryFake:
    def __init__(self, access: OrganizationAccess) -> None:
        self.access = access

    def get_organization_access(self, user_id: int, organization_id: int) -> OrganizationAccess | None:
        return self.access


class OrganizationRepositoryFake:
    def __init__(self, organization: Organization) -> None:
        self.organization = organization

    def get_all_ids(self) -> list[int]:
        raise AssertionError

    def exists_by_tax_id(self, tax_id: str) -> bool:
        raise AssertionError

    def get_by_id(self, organization_id: int) -> Organization | None:
        return self.organization if organization_id == self.organization.id else None

    def create_obj(self, organization_entity: Organization) -> Organization:
        raise AssertionError

    def update_obj(self, organization_entity: Organization, fields: frozenset[str]) -> Organization:
        raise AssertionError


class TaskStatusRepositoryFake:
    def __init__(self, *statuses: TaskStatus) -> None:
        self.statuses = {status.id: status for status in statuses}
        self.task_counts: dict[int, int] = {}
        self.updated_fields: list[tuple[str, ...]] = []

    def get_all_for_organization(self, organization_id: int) -> list[TaskStatus]:
        own = [status for status in self.statuses.values() if status.organization_id == organization_id]
        return sorted(own, key=lambda status: status.position.value)

    def get_task_counts(self, organization_id: int) -> dict[int, int]:
        return self.task_counts

    def create_obj(self, status: TaskStatus) -> TaskStatus:
        return self._save(replace(status, id=100 + len(self.statuses)))

    def update_obj(self, status: TaskStatus, fields: tuple[str, ...]) -> TaskStatus:
        self.updated_fields.append(fields)
        return self._save(status)

    def set_order(self, status_ids: tuple[int, ...]) -> None:
        for index, status_id in enumerate(status_ids):
            self.statuses[status_id] = replace(self.statuses[status_id], position=Position(index))

    def delete_and_clear_tasks(self, status_id: int) -> int:
        del self.statuses[status_id]
        return self.task_counts.pop(status_id, 0)

    def delete_if_unused(self, status_id: int) -> bool:
        if self.task_counts.get(status_id):
            return False
        del self.statuses[status_id]
        return True

    def _save(self, status: TaskStatus) -> TaskStatus:
        if status.is_default:
            self.statuses = {key: replace(other, is_default=False) for key, other in self.statuses.items()}
        self.statuses[status.id] = status
        return status


class ProjectRepositoryFake:
    def __init__(self, *projects: Project) -> None:
        self.projects = {project.id: project for project in projects}

    def exists_in_organization(self, project_id: int, organization_id: int) -> bool:
        raise AssertionError

    def get_by_id(self, project_id: int) -> Project | None:
        return self.projects.get(project_id)

    def get_project_page_for_organization(
        self, organization_id: int, limit: int, offset: int
    ) -> EntityListPage[Project]:
        raise AssertionError

    def create_obj(self, project_entity: Project) -> Project:
        raise AssertionError


class MemberRepositoryFake:
    def __init__(self, member: OrganizationMember | None) -> None:
        self.member = member

    def exists(self, organization_id: int, user_id: int) -> bool:
        raise AssertionError

    def get_by_id(self, member_id: int) -> OrganizationMember | None:
        raise AssertionError

    def get_member_by_user_id(self, organization_id: int, user_id: int) -> OrganizationMember | None:
        return self.member

    def create_obj(self, member_entity: OrganizationMember) -> OrganizationMember:
        raise AssertionError

    def get_member_page_for_organization(
        self,
        organization_id: int,
        search: str | None,
        status: MemberStatus | None,
        limit: int,
        offset: int,
    ) -> EntityListPage[MemberListItem]:
        raise AssertionError


class TaskRepositoryFake:
    def __init__(self, *tasks: Task) -> None:
        self.tasks = {task.id: task for task in tasks}
        self.saved_fields: frozenset[str] | None = None

    def exists_in_organization(self, task_id: int, organization_id: int) -> bool:
        raise AssertionError

    def get_by_id(self, task_id: int) -> Task | None:
        return self.tasks.get(task_id)

    def get_descendants(self, task_id: int) -> tuple[Task, ...]:
        children = [task for task in self.tasks.values() if task.parent_id == task_id]
        nested = [task for child in children if child.id for task in self.get_descendants(child.id)]
        return (*children, *nested)

    def create_obj(self, task: Task) -> Task:
        created = replace(task, id=100)
        self.tasks[created.id] = created
        return created

    def update_obj(self, task: Task, fields: frozenset[str]) -> Task:
        self.saved_fields = fields
        self.tasks[task.id] = task
        return task

    def get_task_page_for_organization(
        self,
        organization_id: int,
        today: date,
        project_id: int | None,
        only_overdue: bool,
        only_without_status: bool,
        limit: int,
        offset: int,
    ) -> EntityListPage[Task]:
        raise AssertionError
