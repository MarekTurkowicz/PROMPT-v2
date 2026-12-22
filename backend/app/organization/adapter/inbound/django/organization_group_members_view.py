from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from app.organization.adapter.inbound.django.serializers.group_members_deserializer import (
    AddMembersToGroupDeserializer,
    RemoveMembersFromGroupDeserializer,
)
from app.organization.core.domain.group_members_result import SkippedGroupMember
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
            {"added_member_ids": list(result.added_member_ids), "skipped": _skipped_payload(result.skipped)},
            status=status.HTTP_200_OK,
        )

    def delete(
        self, request: Request, organization_id: int, group_id: int, *args: object, **kwargs: object
    ) -> Response:
        member_ids = ",".join(request.query_params.getlist("member_ids"))
        serializer = RemoveMembersFromGroupDeserializer(data={"member_ids": member_ids})
        serializer.is_valid(raise_exception=True)
        command = serializer.create_command(organization_id, group_id)
        result = self.remove_members_from_group.execute(get_actor(request), command)
        return Response(
            {
                "removed_member_ids": list(result.removed_member_ids),
                "skipped": _skipped_payload(result.skipped),
            },
            status=status.HTTP_200_OK,
        )


def _skipped_payload(skipped: tuple[SkippedGroupMember, ...]) -> list[dict[str, object]]:
    return [{"member_id": item.member_id, "reason": item.reason.value} for item in skipped]
