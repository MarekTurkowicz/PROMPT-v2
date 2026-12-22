from app.annotation.core.domain.exceptions import InvalidCommentTargetError
from app.project.core.domain.exceptions import ProjectNotFoundError
from app.project.core.ports.spi.db.repositories.project_port import ProjectPort
from app.task.core.domain.exceptions import TaskNotFoundError
from app.task.core.ports.spi.db.repositories.task_port import TaskPort


class CommentTargetChecker:
    def __init__(self, task_repository: TaskPort, project_repository: ProjectPort) -> None:
        self._task_repository = task_repository
        self._project_repository = project_repository

    def check(self, organization_id: int, task_id: int | None, project_id: int | None) -> None:
        if task_id is not None and project_id is None:
            if not self._task_repository.exists_in_organization(task_id, organization_id):
                raise TaskNotFoundError(task_id)
        elif project_id is not None and task_id is None:
            if not self._project_repository.exists_in_organization(project_id, organization_id):
                raise ProjectNotFoundError(project_id)
        else:
            raise InvalidCommentTargetError(
                {"task_id": task_id, "project_id": project_id},
                "must be exactly one of a task and a project.",
            )
