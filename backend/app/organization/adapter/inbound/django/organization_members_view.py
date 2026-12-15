from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from app.organization.adapter.inbound.django.serializers.send_organization_invitation_deserializer import (
    SendOrganizationInvitationDeserializer,
)
from app.organization.core.ports.api.send_organization_invitation_port import (
    SendOrganizationInvitationPort,
)
from app.shared.adapter.inbound.django.actor import get_actor


class OrganizationMembersView(APIView):
    send_organization_invitation: SendOrganizationInvitationPort = None  # type: ignore[assignment]  # set via as_view()

    def post(self, request: Request, organization_id: int, *args: object, **kwargs: object) -> Response:
        serializer = SendOrganizationInvitationDeserializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        command = serializer.create_command(organization_id)
        member = self.send_organization_invitation.execute(get_actor(request), command)
        return Response(
            {
                "id": member.id,
                "organization_id": member.organization_id,
                "user_id": member.user_id,
                "status": member.status.value,
                "email": member.email,
                "phone": member.phone,
                "job_title": member.job_title,
                "avatar_url": member.avatar_url,
                "joined_at": member.joined_at,
            },
            status=status.HTTP_201_CREATED,
        )
