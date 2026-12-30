from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from app.organization.adapter.inbound.django.group_response import group_payload
from app.organization.adapter.inbound.django.serializers.create_group_deserializer import (
    CreateGroupDeserializer,
)
from app.organization.adapter.inbound.django.serializers.update_group_deserializer import (
    UpdateGroupDeserializer,
)
from app.organization.core.ports.api.commands.delete_group_command import DeleteGroupCommand
from app.organization.core.ports.api.create_group_port import CreateGroupPort
from app.organization.core.ports.api.delete_group_port import DeleteGroupPort
from app.organization.core.ports.api.get_group_list_port import GetGroupListPort
from app.organization.core.ports.api.queries.get_group_list_query import GetGroupListQuery
from app.organization.core.ports.api.update_group_port import UpdateGroupPort
from app.shared.adapter.inbound.django.actor import get_actor


class OrganizationGroupsView(APIView):
    get_group_list: GetGroupListPort = None  # type: ignore[assignment]
    create_group: CreateGroupPort = None  # type: ignore[assignment]

    def get(self, request: Request, organization_id: int, *args: object, **kwargs: object) -> Response:
        groups = self.get_group_list.execute(get_actor(request), GetGroupListQuery(organization_id))
        return Response({"items": [group_payload(group) for group in groups]}, status=status.HTTP_200_OK)

    def post(self, request: Request, organization_id: int, *args: object, **kwargs: object) -> Response:
        serializer = CreateGroupDeserializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        group = self.create_group.execute(get_actor(request), serializer.create_command(organization_id))
        return Response(group_payload(group), status=status.HTTP_201_CREATED)


class OrganizationGroupView(APIView):
    update_group: UpdateGroupPort = None  # type: ignore[assignment]
    delete_group: DeleteGroupPort = None  # type: ignore[assignment]

    def patch(
        self, request: Request, organization_id: int, group_id: int, *args: object, **kwargs: object
    ) -> Response:
        serializer = UpdateGroupDeserializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        command = serializer.create_command(organization_id, group_id)
        group = self.update_group.execute(get_actor(request), command)
        return Response(group_payload(group), status=status.HTTP_200_OK)

    def delete(
        self, request: Request, organization_id: int, group_id: int, *args: object, **kwargs: object
    ) -> Response:
        self.delete_group.execute(get_actor(request), DeleteGroupCommand(organization_id, group_id))
        return Response(status=status.HTTP_204_NO_CONTENT)
