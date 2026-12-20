from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from app.shared.adapter.inbound.django.actor import get_actor
from app.shared.core.domain.entity_list_page import EntityListPage
from app.task.adapter.inbound.django.serializers.get_organization_task_list_deserializer import (
    GetOrganizationTaskListDeserializer,
)
from app.task.core.domain.entities.task import Task
from app.task.core.ports.api.get_organization_task_list_port import (
    GetOrganizationTaskListPort,
)


class OrganizationTasksView(APIView):
    get_organization_task_list: GetOrganizationTaskListPort = None  # type: ignore[assignment]  # set via as_view()

    def get(self, request: Request, organization_id: int, *args: object, **kwargs: object) -> Response:
        serializer = GetOrganizationTaskListDeserializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        query = serializer.create_query(organization_id)
        page = self.get_organization_task_list.execute(
            get_actor(request),
            query,
        )
        return Response(
            _page_payload(page, offset=query.offset, limit=query.limit),
            status=status.HTTP_201_CREATED,
        )


def _page_payload(page: EntityListPage[Task], **kwargs: object) -> dict[str, object]:
    return {
        "items": [_item_payload(item) for item in page.items],
        "total": page.total,
        **kwargs,
    }


def _item_payload(item: Task) -> dict[str, object]:
    status_category = item.status_category
    return {
        "id": item.id,
        "project_id": item.project_id,
        "title": item.title,
        "priority": item.priority.value,
        "start_date": None if item.start_date is None else item.start_date.isoformat(),
        "due_date": None if item.due_date is None else item.due_date.isoformat(),
        "status_id": item.status_id,
        "status_category": None if status_category is None else status_category.value,
    }
