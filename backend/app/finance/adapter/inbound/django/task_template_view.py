from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from app.finance.adapter.inbound.django.serializers.create_task_template_deserializer import (
    CreateTaskTemplateDeserializer,
)
from app.finance.adapter.inbound.django.serializers.delete_task_templates_deserializer import (
    DeleteTaskTemplatesDeserializer,
)
from app.finance.adapter.inbound.django.serializers.update_task_template_deserializer import (
    UpdateTaskTemplateDeserializer,
)
from app.finance.adapter.inbound.django.serializers.update_task_templates_deserializer import (
    UpdateTaskTemplatesDeserializer,
)
from app.finance.core.domain.entities.task_template import TaskTemplate
from app.finance.core.domain.task_template_bulk_results import SkippedTaskTemplate
from app.finance.core.ports.api.create_task_template_port import CreateTaskTemplatePort
from app.finance.core.ports.api.delete_task_templates_port import DeleteTaskTemplatesPort
from app.finance.core.ports.api.get_task_template_list_port import GetTaskTemplateListPort
from app.finance.core.ports.api.queries.get_task_template_list_query import GetTaskTemplateListQuery
from app.finance.core.ports.api.update_task_template_port import UpdateTaskTemplatePort
from app.finance.core.ports.api.update_task_templates_port import UpdateTaskTemplatesPort
from app.shared.adapter.inbound.django.actor import get_actor


class FundingTaskTemplatesView(APIView):
    get_task_template_list: GetTaskTemplateListPort = None  # type: ignore[assignment]
    create_task_template: CreateTaskTemplatePort = None  # type: ignore[assignment]
    update_task_templates: UpdateTaskTemplatesPort = None  # type: ignore[assignment]
    delete_task_templates: DeleteTaskTemplatesPort = None  # type: ignore[assignment]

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

    def patch(
        self,
        request: Request,
        organization_id: int,
        funding_id: int,
        *args: object,
        **kwargs: object,
    ) -> Response:
        serializer = UpdateTaskTemplatesDeserializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        command = serializer.create_command(organization_id, funding_id)
        result = self.update_task_templates.execute(get_actor(request), command)
        return Response(
            {
                "updated_task_template_ids": list(result.updated_task_template_ids),
                "skipped": _skipped_payload(result.skipped),
            },
            status=status.HTTP_200_OK,
        )

    def delete(
        self,
        request: Request,
        organization_id: int,
        funding_id: int,
        *args: object,
        **kwargs: object,
    ) -> Response:
        serializer = DeleteTaskTemplatesDeserializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        command = serializer.create_command(organization_id, funding_id)
        result = self.delete_task_templates.execute(get_actor(request), command)
        return Response(
            {
                "deleted_task_template_ids": list(result.deleted_task_template_ids),
                "skipped": _skipped_payload(result.skipped),
            },
            status=status.HTTP_200_OK,
        )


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


def _skipped_payload(skipped: tuple[SkippedTaskTemplate, ...]) -> list[dict[str, object]]:
    return [{"task_template_id": item.task_template_id, "reason": item.reason.value} for item in skipped]


def _item_payload(item: TaskTemplate) -> dict[str, object]:
    return {
        "id": item.id,
        "funding_id": item.funding_id,
        "title": item.title,
        "description": item.description,
        "status_id": item.status_id,
        "status_category": item.status_category.value,
        "priority": item.priority.value,
        "est_hours": None if item.est_hours is None else str(item.est_hours.value),
        "due_days": None if item.due_days is None else item.due_days.value,
    }
