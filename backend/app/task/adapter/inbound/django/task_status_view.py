from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from app.shared.adapter.inbound.django.actor import get_actor
from app.task.adapter.inbound.django.serializers.create_task_status_deserializer import (
    CreateTaskStatusDeserializer,
)
from app.task.adapter.inbound.django.serializers.delete_task_statuses_deserializer import (
    DeleteTaskStatusesDeserializer,
)
from app.task.adapter.inbound.django.serializers.reorder_task_statuses_deserializer import (
    ReorderTaskStatusesDeserializer,
)
from app.task.adapter.inbound.django.serializers.update_task_status_deserializer import (
    UpdateTaskStatusDeserializer,
)
from app.task.core.domain.entities.task_status import TaskStatus
from app.task.core.ports.api.create_task_status_port import CreateTaskStatusPort
from app.task.core.ports.api.delete_task_statuses_port import DeleteTaskStatusesPort
from app.task.core.ports.api.get_task_status_list_port import GetTaskStatusListPort
from app.task.core.ports.api.queries.get_task_status_list_query import GetTaskStatusListQuery
from app.task.core.ports.api.reorder_task_statuses_port import ReorderTaskStatusesPort
from app.task.core.ports.api.update_task_status_port import UpdateTaskStatusPort


class TaskStatusesView(APIView):
    get_task_status_list: GetTaskStatusListPort = None  # type: ignore[assignment]
    create_task_status: CreateTaskStatusPort = None  # type: ignore[assignment]
    delete_task_statuses: DeleteTaskStatusesPort = None  # type: ignore[assignment]

    def get(self, request: Request, organization_id: int) -> Response:
        items = self.get_task_status_list.execute(get_actor(request), GetTaskStatusListQuery(organization_id))
        return Response(
            {"items": [{**_status_payload(item.status), "task_count": item.task_count} for item in items]},
            status=status.HTTP_200_OK,
        )

    def post(self, request: Request, organization_id: int) -> Response:
        serializer = CreateTaskStatusDeserializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        created = self.create_task_status.execute(
            get_actor(request), serializer.create_command(organization_id)
        )
        return Response(_status_payload(created), status=status.HTTP_201_CREATED)

    def delete(self, request: Request, organization_id: int) -> Response:
        serializer = DeleteTaskStatusesDeserializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        result = self.delete_task_statuses.execute(
            get_actor(request), serializer.create_command(organization_id)
        )
        return Response(
            {
                "deleted_status_ids": list(result.deleted_status_ids),
                "archived_status_ids": list(result.archived_status_ids),
                "tasks_without_status": result.tasks_without_status,
                "skipped": [
                    {"status_id": item.status_id, "reason": item.reason.value} for item in result.skipped
                ],
                "suggested_default_status_id": result.suggested_default_status_id,
            },
            status=status.HTTP_200_OK,
        )


class TaskStatusView(APIView):
    update_task_status: UpdateTaskStatusPort = None  # type: ignore[assignment]

    def patch(self, request: Request, organization_id: int, status_id: int) -> Response:
        serializer = UpdateTaskStatusDeserializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        updated = self.update_task_status.execute(
            get_actor(request), serializer.create_command(organization_id, status_id)
        )
        return Response(_status_payload(updated), status=status.HTTP_200_OK)


class TaskStatusOrderView(APIView):
    reorder_task_statuses: ReorderTaskStatusesPort = None  # type: ignore[assignment]

    def put(self, request: Request, organization_id: int) -> Response:
        serializer = ReorderTaskStatusesDeserializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.reorder_task_statuses.execute(get_actor(request), serializer.create_command(organization_id))
        return Response(status=status.HTTP_204_NO_CONTENT)


def _status_payload(task_status: TaskStatus) -> dict[str, object]:
    return {
        "id": task_status.id,
        "name": task_status.name,
        "category": task_status.category.value,
        "color": task_status.color.value,
        "position": task_status.position.value,
        "is_default": task_status.is_default,
        "is_active": task_status.is_active,
    }
