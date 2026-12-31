from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from app.organization.adapter.inbound.django.organization_response import organization_payload
from app.organization.adapter.inbound.django.serializers.create_organization_deserializer import (
    CreateOrganizationDeserializer,
)
from app.organization.core.ports.api.create_organization_port import (
    CreateOrganizationPort,
)
from app.shared.adapter.inbound.django.actor import get_actor


class OrganizationView(APIView):
    create_organization: CreateOrganizationPort = None  # type: ignore[assignment]  # set via as_view()

    def post(self, request: Request, *args: object, **kwargs: object) -> Response:
        serializer = CreateOrganizationDeserializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        command = serializer.create_command()
        organization = self.create_organization.execute(get_actor(request), command)
        return Response(organization_payload(organization), status=status.HTTP_201_CREATED)
