from datetime import datetime

from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from app.organization.adapter.inbound.django.organization_response import settings_payload
from app.organization.adapter.inbound.django.serializers.update_organization_deserializer import (
    UpdateOrganizationDeserializer,
)
from app.organization.core.domain.entities.organization import Organization
from app.organization.core.ports.api.get_organization_port import GetOrganizationPort
from app.organization.core.ports.api.queries.get_organization_query import GetOrganizationQuery
from app.organization.core.ports.api.update_organization_port import UpdateOrganizationPort
from app.shared.adapter.inbound.django.actor import get_actor


class OrganizationDetailsView(APIView):
    get_organization: GetOrganizationPort = None  # type: ignore[assignment]
    update_organization: UpdateOrganizationPort = None  # type: ignore[assignment]

    def get(self, request: Request, organization_id: int, *args: object, **kwargs: object) -> Response:
        query = GetOrganizationQuery(organization_id)
        organization = self.get_organization.execute(get_actor(request), query)
        return Response(_organization_payload(organization), status=status.HTTP_200_OK)

    def patch(self, request: Request, organization_id: int, *args: object, **kwargs: object) -> Response:
        serializer = UpdateOrganizationDeserializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        command = serializer.create_command(organization_id)
        organization = self.update_organization.execute(get_actor(request), command)
        return Response(_organization_payload(organization), status=status.HTTP_200_OK)


def _organization_payload(organization: Organization) -> dict[str, object]:
    return {
        "id": organization.id,
        "name": organization.name,
        "tax_id": None if organization.tax_id is None else organization.tax_id.value,
        "is_active": organization.is_active,
        "created_at": _iso(organization.created_at),
        "modified_at": _iso(organization.modified_at),
        "settings": settings_payload(organization.settings),
    }


def _iso(value: datetime | None) -> str | None:
    return None if value is None else value.isoformat()
