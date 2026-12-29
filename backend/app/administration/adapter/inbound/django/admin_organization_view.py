from typing import Any

from rest_framework.parsers import JSONParser
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from app.administration.adapter.inbound.django.serializers.get_admin_list_deserializer import (
    GetAdminListDeserializer,
)
from app.administration.adapter.inbound.django.serializers.set_active_deserializer import (
    SetActiveDeserializer,
)
from app.administration.core.ports.api.commands.set_organization_active_command import (
    SetOrganizationActiveCommand,
)
from app.administration.core.ports.api.get_admin_organization_list_port import (
    GetAdminOrganizationListPort,
)
from app.administration.core.ports.api.set_organization_active_port import (
    SetOrganizationActivePort,
)
from app.organization.core.domain.entities.organization import Organization
from app.shared.adapter.inbound.django.actor import get_actor


class AdminOrganizationListView(APIView):
    get_admin_organization_list: GetAdminOrganizationListPort = None  # type: ignore[assignment]

    def get(self, request: Request, *args: object, **kwargs: object) -> Response:
        serializer = GetAdminListDeserializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        query = serializer.create_query()
        page = self.get_admin_organization_list.execute(get_actor(request), query)
        return Response(
            {
                "items": [_item_payload(item) for item in page.items],
                "total": page.total,
                "limit": query.limit,
                "offset": query.offset,
            }
        )


class AdminOrganizationView(APIView):
    # A form without is_active would be read as False and block the organization.
    parser_classes = (JSONParser,)
    set_organization_active: SetOrganizationActivePort = None  # type: ignore[assignment]

    def patch(self, request: Request, organization_id: int, *args: object, **kwargs: object) -> Response:
        serializer = SetActiveDeserializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        command = SetOrganizationActiveCommand(organization_id, serializer.validated_data["is_active"])
        organization = self.set_organization_active.execute(get_actor(request), command)
        return Response(_item_payload(organization))


def _item_payload(organization: Organization) -> dict[str, Any]:
    return {
        "id": organization.id,
        "name": organization.name,
        "tax_id": None if organization.tax_id is None else organization.tax_id.value,
        "is_active": organization.is_active,
        "created_at": organization.created_at,
    }
