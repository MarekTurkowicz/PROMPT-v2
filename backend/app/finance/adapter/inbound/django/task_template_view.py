from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from app.finance.adapter.inbound.django.serializers.create_task_template_deserializer import (
    CreateTaskTemplateDeserializer,
)
from app.finance.adapter.inbound.django.serializers.update_task_template_deserializer import (
    UpdateTaskTemplateDeserializer,
)
from app.finance.core.domain.entities.task_template import TaskTemplate
from app.finance.core.ports.api.create_task_template_port import CreateTaskTemplatePort
from app.finance.core.ports.api.get_task_template_list_port import GetTaskTemplateListPort
from app.finance.core.ports.api.queries.get_task_template_list_query import GetTaskTemplateListQuery
from app.finance.core.ports.api.update_task_template_port import UpdateTaskTemplatePort
from app.shared.adapter.inbound.django.actor import get_actor


class FundingTaskTemplatesView(APIView):
    get_task_template_list: GetTaskTemplateListPort = None  # type: ignore[assignment]
    create_task_template: CreateTaskTemplatePort = None  # type: ignore[assignment]

    def get(
        self,
        request: Request,
        organization_id: int,
        funding_id: int,
        *args: object,
        **kwargs: object,
    ) -> Response:
        query = GetTaskTemplateListQuery(organization_id=organization_id, funding_id=funding_id)
        templates = self.get_task_template_list.execute(get_actor(request), query)
        return Response({"items": [_item_payload(item) for item in templates]}, status=status.HTTP_200_OK)

    def post(
        self,
        request: Request,
        organization_id: int,
        funding_id: int,
        *args: object,
        **kwargs: object,
    ) -> Response:
        serializer = CreateTaskTemplateDeserializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        command = serializer.create_command(organization_id, funding_id)
        template = self.create_task_template.execute(get_actor(request), command)
        return Response(_item_payload(template), status=status.HTTP_201_CREATED)


class FundingTaskTemplateDetailsView(APIView):
    update_task_template: UpdateTaskTemplatePort = None  # type: ignore[assignment]

    def patch(
        self,
        request: Request,
        organization_id: int,
        funding_id: int,
        task_template_id: int,
        *args: object,
        **kwargs: object,
    ) -> Response:
        serializer = UpdateTaskTemplateDeserializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        command = serializer.create_command(organization_id, funding_id, task_template_id)
        template = self.update_task_template.execute(get_actor(request), command)
        return Response(_item_payload(template), status=status.HTTP_200_OK)


def _item_payload(item: TaskTemplate) -> dict[str, object]:
    return {
        "id": item.id,
        "funding_id": item.funding_id,
        "title": item.title,
        "description": item.description,
        "default_priority": item.default_priority.value,
        "default_est_hours": None if item.default_est_hours is None else str(item.default_est_hours.value),
        "default_due_days": None if item.default_due_days is None else item.default_due_days.value,
    }
