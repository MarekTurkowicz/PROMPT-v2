from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from app.organization.core.domain.entities.organization_member import OrganizationMember
from app.organization.core.ports.api.accept_invitation_port import AcceptInvitationPort
from app.organization.core.ports.api.commands.accept_invitation_command import (
    AcceptInvitationCommand,
)
from app.organization.core.ports.api.commands.decline_invitation_command import (
    DeclineInvitationCommand,
)
from app.organization.core.ports.api.decline_invitation_port import DeclineInvitationPort
from app.shared.adapter.inbound.django.actor import get_actor


def _response(member: OrganizationMember) -> Response:
    return Response(
        {
            "id": member.id,
            "organization_id": member.organization_id,
            "user_id": member.user_id,
            "status": member.status.value,
            "joined_at": member.joined_at,
        },
        status=status.HTTP_200_OK,
    )


class AcceptInvitationView(APIView):
    accept_invitation: AcceptInvitationPort = None  # type: ignore[assignment]  # set via as_view()

    def post(self, request: Request, organization_id: int, *args: object, **kwargs: object) -> Response:
        command = AcceptInvitationCommand(organization_id)
        return _response(self.accept_invitation.execute(get_actor(request), command))


class DeclineInvitationView(APIView):
    decline_invitation: DeclineInvitationPort = None  # type: ignore[assignment]  # set via as_view()

    def post(self, request: Request, organization_id: int, *args: object, **kwargs: object) -> Response:
        command = DeclineInvitationCommand(organization_id)
        return _response(self.decline_invitation.execute(get_actor(request), command))
