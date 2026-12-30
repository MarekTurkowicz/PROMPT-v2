from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from app.project.adapter.inbound.django.serializers.create_project_deserializer import (
    CreateProjectDeserializer,
)
from app.project.adapter.inbound.django.serializers.get_organization_project_list_deserializer import (
    GetOrganizationProjectListDeserializer,
)
from app.project.core.domain.entities.project import Project
from app.project.core.ports.api.create_project_port import CreateProjectPort
from app.project.core.ports.api.get_organization_project_list_port import (
    GetOrganizationProjectListPort,
)
from app.shared.adapter.inbound.django.actor import get_actor
from app.shared.core.domain.entity_list_page import EntityListPage


class OrganizationProjectsView(APIView):
    get_organization_project_list: GetOrganizationProjectListPort = None  # type: ignore[assignment]
    create_project: CreateProjectPort = None  # type: ignore[assignment]

    def get(self, request: Request, organization_id: int, *args: object, **kwargs: object) -> Response:
        serializer = GetOrganizationProjectListDeserializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        query = serializer.create_query(organization_id)
        page = self.get_organization_project_list.execute(get_actor(request), query)
        return Response(
            _page_payload(page, offset=query.offset, limit=query.limit),
            status=status.HTTP_200_OK,
        )

    def post(self, request: Request, organization_id: int, *args: object, **kwargs: object) -> Response:
        serializer = CreateProjectDeserializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        command = serializer.create_command(organization_id)
        project = self.create_project.execute(get_actor(request), command)
        return Response(_item_payload(project), status=status.HTTP_201_CREATED)


def _page_payload(page: EntityListPage[Project], **kwargs: object) -> dict[str, object]:
    return {
        "items": [_item_payload(item) for item in page.items],
        "total": page.total,
        **kwargs,
    }


def _item_payload(item: Project) -> dict[str, object]:
    return {
        "id": item.id,
        "owner_id": item.owner_id,
        "name": item.name,
        "description": item.description,
        "status": item.status.value,
        "start_date": None if item.start_date is None else item.start_date.isoformat(),
        "end_date": None if item.end_date is None else item.end_date.isoformat(),
        "created_at": item.created_at,
        "updated_at": item.updated_at,
    }
