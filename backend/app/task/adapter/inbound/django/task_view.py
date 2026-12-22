from datetime import date, datetime

from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from app.shared.adapter.inbound.django.actor import get_actor
from app.task.adapter.inbound.django.serializers.create_task_deserializer import CreateTaskDeserializer
from app.task.adapter.inbound.django.serializers.update_task_deserializer import UpdateTaskDeserializer
from app.task.core.domain.entities.task import Task
from app.task.core.ports.api.create_task_port import CreateTaskPort
from app.task.core.ports.api.get_task_details_port import GetTaskDetailsPort
from app.task.core.ports.api.queries.get_task_details_query import GetTaskDetailsQuery
from app.task.core.ports.api.update_task_port import UpdateTaskPort


class ProjectTasksView(APIView):
    create_task: CreateTaskPort = None  # type: ignore[assignment]

    def post(self, request: Request, organization_id: int, project_id: int) -> Response:
        serializer = CreateTaskDeserializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        task = self.create_task.execute(
            get_actor(request), serializer.create_command(organization_id, project_id)
        )
        return Response(_task_payload(task), status=status.HTTP_201_CREATED)


class TaskView(APIView):
    get_task_details: GetTaskDetailsPort = None  # type: ignore[assignment]
    update_task: UpdateTaskPort = None  # type: ignore[assignment]

    def get(self, request: Request, organization_id: int, task_id: int) -> Response:
        details = self.get_task_details.execute(
            get_actor(request), GetTaskDetailsQuery(organization_id, task_id)
        )
        return Response(
            {
                **_task_payload(details.task),
                "subtasks": [_task_payload(subtask) for subtask in details.subtasks],
                "subtask_count": details.subtask_count,
                "open_subtask_count": details.open_subtask_count,
            },
            status=status.HTTP_200_OK,
        )

    def patch(self, request: Request, organization_id: int, task_id: int) -> Response:
        serializer = UpdateTaskDeserializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        task = self.update_task.execute(
            get_actor(request), serializer.create_command(organization_id, task_id)
        )
        return Response(_task_payload(task), status=status.HTTP_200_OK)


def _task_payload(task: Task) -> dict[str, object]:
    return {
        "id": task.id,
        "project_id": task.project_id,
        "parent_id": task.parent_id,
        "title": task.title,
        "description": task.description,
        "priority": task.priority.value,
        "status_id": task.status_id,
        "status_category": task.status_category.value,
        "previous_status_name": task.previous_status_name,
        "start_date": _iso(task.start_date),
        "due_date": _iso(task.due_date),
        "est_hours": None if task.est_hours is None else str(task.est_hours.value),
        "created_by_id": task.created_by_id,
        "created_at": _iso(task.created_at),
        "updated_at": _iso(task.updated_at),
    }


def _iso(value: date | datetime | None) -> str | None:
    return None if value is None else value.isoformat()
