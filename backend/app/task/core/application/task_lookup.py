from app.project.core.domain.entities.project import Project
from app.project.core.domain.exceptions import ProjectNotFoundError
from app.project.core.ports.spi.db.repositories.project_port import ProjectPort
from app.task.core.domain.entities.task import Task
from app.task.core.domain.entities.task_status import TaskStatus
from app.task.core.domain.exceptions import (
    InvalidParentTaskError,
    InvalidTaskStatusError,
    TaskNotFoundError,
)
from app.task.core.ports.spi.db.repositories.task_port import TaskPort
from app.task.core.ports.spi.db.repositories.task_status_port import TaskStatusPort


def get_organization_project(
    project_repository: ProjectPort, organization_id: int, project_id: int
) -> Project:
    project = project_repository.get_by_id(project_id)
    if project is None or project.organization_id != organization_id:
        raise ProjectNotFoundError(project_id)
    return project


def get_organization_task(
    task_repository: TaskPort, project_repository: ProjectPort, organization_id: int, task_id: int
) -> tuple[Task, Project]:
    task = task_repository.get_by_id(task_id)
    project = None if task is None else project_repository.get_by_id(task.project_id)
    if task is None or project is None or project.organization_id != organization_id:
        raise TaskNotFoundError(task_id)
    return task, project


def get_selectable_status(status_repository: TaskStatusPort, project: Project, status_id: int) -> TaskStatus:
    for status in status_repository.get_all_for_organization(project.organization_id):
        if status.id == status_id and status.is_active and status_id not in project.hidden_status_ids:
            return status
    raise InvalidTaskStatusError(status_id, "must be an active status available in the project.")


def check_parent_project(task_repository: TaskPort, parent_id: int, project_id: int) -> None:
    parent = task_repository.get_by_id(parent_id)
    if parent is None or parent.project_id != project_id:
        raise InvalidParentTaskError(parent_id, "must be a task of the same project.")
