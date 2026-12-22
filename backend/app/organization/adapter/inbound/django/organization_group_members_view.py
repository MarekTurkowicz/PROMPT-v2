from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from app.organization.adapter.inbound.django.serializers.group_members_deserializer import (
    AddMembersToGroupDeserializer,
    RemoveMembersFromGroupDeserializer,
)
from app.organization.core.ports.api.add_members_to_group_port import AddMembersToGroupPort
from app.organization.core.ports.api.remove_members_from_group_port import (
    RemoveMembersFromGroupPort,
)
from app.shared.adapter.inbound.django.actor import get_actor


class OrganizationGroupMembersView(APIView):
    add_members_to_group: AddMembersToGroupPort = None  # type: ignore[assignment]
    remove_members_from_group: RemoveMembersFromGroupPort = None  # type: ignore[assignment]

    def post(
        self, request: Request, organization_id: int, group_id: int, *args: object, **kwargs: object
    ) -> Response:
        serializer = AddMembersToGroupDeserializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        command = serializer.create_command(organization_id, group_id)
        result = self.add_members_to_group.execute(get_actor(request), command)
        return Response(
            {
                "added_member_ids": list(result.added_member_ids),
                "skipped": [
                    {"member_id": item.member_id, "reason": item.reason.value} for item in result.skipped
                ],
            },
            status=status.HTTP_200_OK,
        )

    def delete(
        self, request: Request, organization_id: int, group_id: int, *args: object, **kwargs: object
    ) -> Response:
        serializer = RemoveMembersFromGroupDeserializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        command = serializer.create_command(organization_id, group_id)
        self.remove_members_from_group.execute(get_actor(request), command)
        return Response(status=status.HTTP_204_NO_CONTENT)
