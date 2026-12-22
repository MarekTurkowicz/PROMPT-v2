from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from app.organization.adapter.inbound.django.member_response import member_payload
from app.organization.adapter.inbound.django.serializers.update_member_profile_deserializer import (
    UpdateMemberProfileDeserializer,
)
from app.organization.core.ports.api.commands.update_member_profile_command import (
    UpdateMemberProfileCommand,
)
from app.organization.core.ports.api.commands.update_own_member_profile_command import (
    UpdateOwnMemberProfileCommand,
)
from app.organization.core.ports.api.get_organization_member_port import GetOrganizationMemberPort
from app.organization.core.ports.api.get_own_member_profile_port import GetOwnMemberProfilePort
from app.organization.core.ports.api.queries.get_organization_member_query import (
    GetOrganizationMemberQuery,
)
from app.organization.core.ports.api.queries.get_own_member_profile_query import GetOwnMemberProfileQuery
from app.organization.core.ports.api.update_member_profile_port import UpdateMemberProfilePort
from app.organization.core.ports.api.update_own_member_profile_port import (
    UpdateOwnMemberProfilePort,
)
from app.shared.adapter.inbound.django.actor import get_actor


class OrganizationMemberView(APIView):
    get_organization_member: GetOrganizationMemberPort = None  # type: ignore[assignment]
    update_member_profile: UpdateMemberProfilePort = None  # type: ignore[assignment]

    def get(
        self, request: Request, organization_id: int, member_id: int, *args: object, **kwargs: object
    ) -> Response:
        query = GetOrganizationMemberQuery(organization_id, member_id)
        item = self.get_organization_member.execute(get_actor(request), query)
        return Response(member_payload(item), status=status.HTTP_200_OK)

    def patch(
        self, request: Request, organization_id: int, member_id: int, *args: object, **kwargs: object
    ) -> Response:
        serializer = UpdateMemberProfileDeserializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        command = UpdateMemberProfileCommand(organization_id, member_id, serializer.create_changes())
        item = self.update_member_profile.execute(get_actor(request), command)
        return Response(member_payload(item), status=status.HTTP_200_OK)


class OwnMemberProfileView(APIView):
    get_own_member_profile: GetOwnMemberProfilePort = None  # type: ignore[assignment]
    update_own_member_profile: UpdateOwnMemberProfilePort = None  # type: ignore[assignment]

    def get(self, request: Request, organization_id: int, *args: object, **kwargs: object) -> Response:
        item = self.get_own_member_profile.execute(
            get_actor(request), GetOwnMemberProfileQuery(organization_id)
        )
        return Response(member_payload(item), status=status.HTTP_200_OK)

    def patch(self, request: Request, organization_id: int, *args: object, **kwargs: object) -> Response:
        serializer = UpdateMemberProfileDeserializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        command = UpdateOwnMemberProfileCommand(organization_id, serializer.create_changes())
        item = self.update_own_member_profile.execute(get_actor(request), command)
        return Response(member_payload(item), status=status.HTTP_200_OK)
