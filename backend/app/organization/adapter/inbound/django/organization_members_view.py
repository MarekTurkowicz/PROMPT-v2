from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from app.organization.adapter.inbound.django.serializers.add_organization_member_deserializer import (
    AddOrganizationMemberDeserializer,
)
from app.organization.adapter.inbound.django.serializers.get_organization_member_list_deserializer import (
    GetOrganizationMemberListDeserializer,
)
from app.organization.core.domain.member_list import MemberListItem
from app.organization.core.ports.api.add_organization_member_port import (
    AddOrganizationMemberPort,
)
from app.organization.core.ports.api.get_organization_member_list_port import (
    GetOrganizationMemberListPort,
)
from app.shared.adapter.inbound.django.actor import get_actor
from app.shared.core.domain.entity_list_page import EntityListPage


class OrganizationMembersView(APIView):
    add_organization_member: AddOrganizationMemberPort = None  # type: ignore[assignment]  # set via as_view()
    get_organization_member_list: GetOrganizationMemberListPort = None  # type: ignore[assignment]

    def post(self, request: Request, organization_id: int, *args: object, **kwargs: object) -> Response:
        serializer = AddOrganizationMemberDeserializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        command = serializer.create_command(organization_id)
        member = self.add_organization_member.execute(get_actor(request), command)
        return Response(
            {
                "id": member.id,
                "organization_id": member.organization_id,
                "user_id": member.user_id,
                "status": member.status.value,
                "email": member.email.value if member.email else None,
                "phone": member.phone,
                "job_title": member.job_title,
                "avatar_url": member.avatar_url,
                "joined_at": member.joined_at,
            },
            status=status.HTTP_201_CREATED,
        )

    def get(self, request: Request, organization_id: int, *args: object, **kwargs: object) -> Response:
        serializer = GetOrganizationMemberListDeserializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        query = serializer.create_query(organization_id)
        page = self.get_organization_member_list.execute(get_actor(request), query)
        return Response(
            _member_page_payload(page, offset=query.offset, limit=query.limit),
            status=status.HTTP_200_OK,
        )


def _member_page_payload(page: EntityListPage[MemberListItem], **kwargs: object) -> dict[str, object]:
    return {"items": [_member_item_payload(item) for item in page.items], "total": page.total, **kwargs}


def _member_item_payload(item: MemberListItem) -> dict[str, object]:
    member = item.member
    return {
        "id": member.id,
        "user_id": member.user_id,
        "first_name": item.first_name,
        "last_name": item.last_name,
        "email": member.email.value if member.email else None,
        "account_email": item.account_email,
        "phone": member.phone,
        "job_title": member.job_title,
        "avatar_url": member.avatar_url,
        "status": member.status.value,
        "joined_at": None if member.joined_at is None else member.joined_at.isoformat(),
    }
