from typing import Any

from rest_framework.parsers import JSONParser
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from app.access.core.domain.entities.user import User
from app.administration.adapter.inbound.django.serializers.get_admin_list_deserializer import (
    GetAdminListDeserializer,
)
from app.administration.adapter.inbound.django.serializers.set_active_deserializer import (
    SetActiveDeserializer,
)
from app.administration.core.ports.api.commands.set_user_active_command import SetUserActiveCommand
from app.administration.core.ports.api.get_admin_user_list_port import GetAdminUserListPort
from app.administration.core.ports.api.set_user_active_port import SetUserActivePort
from app.shared.adapter.inbound.django.actor import get_actor


class AdminUserListView(APIView):
    get_admin_user_list: GetAdminUserListPort = None  # type: ignore[assignment]

    def get(self, request: Request, *args: object, **kwargs: object) -> Response:
        serializer = GetAdminListDeserializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        query = serializer.create_query()
        page = self.get_admin_user_list.execute(get_actor(request), query)
        return Response(
            {
                "items": [_item_payload(item) for item in page.items],
                "total": page.total,
                "limit": query.limit,
                "offset": query.offset,
            }
        )


class AdminUserView(APIView):
    # A form without is_active would be read as False and block the account.
    parser_classes = (JSONParser,)
    set_user_active: SetUserActivePort = None  # type: ignore[assignment]

    def patch(self, request: Request, user_id: int, *args: object, **kwargs: object) -> Response:
        serializer = SetActiveDeserializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        command = SetUserActiveCommand(user_id, serializer.validated_data["is_active"])
        user = self.set_user_active.execute(get_actor(request), command)
        return Response(_item_payload(user))


def _item_payload(user: User) -> dict[str, Any]:
    return {
        "id": user.id,
        "email": user.email,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "is_active": user.is_active,
        "is_staff": user.is_staff,
    }
