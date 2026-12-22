from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from app.finance.core.domain.entities.task_template import TaskTemplate
from app.finance.core.ports.api.get_task_template_list_port import GetTaskTemplateListPort
from app.finance.core.ports.api.queries.get_task_template_list_query import GetTaskTemplateListQuery
from app.shared.adapter.inbound.django.actor import get_actor


class FundingTaskTemplatesView(APIView):
    get_task_template_list: GetTaskTemplateListPort = None  # type: ignore[assignment]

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
