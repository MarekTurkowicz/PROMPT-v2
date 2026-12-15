from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from app.activity.adapter.inbound.django.serializers.get_activity_list_deserializer import (
    GetActivityListDeserializer,
)
from app.activity.core.ports.api.get_activity_list_port import GetActivityListPort
from app.shared.adapter.inbound.django.actor import get_actor


class ActivityView(APIView):
    get_activity_list: GetActivityListPort = None  # type: ignore[assignment]  # set via as_view()

    def get(self, request: Request, organization_id: int, *args: object, **kwargs: object) -> Response:
        serializer = GetActivityListDeserializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        query = serializer.create_query(organization_id)
        page = self.get_activity_list.execute(get_actor(request), query)
        return Response(
            {
                "items": [
                    {
                        "id": log.id,
                        "organization_id": log.organization_id,
                        "actor_id": log.actor_id,
                        "entity_type": log.entity_type.value,
                        "entity_id": log.entity_id,
                        "action": log.action.value,
                        "changes": {field: [old, new] for field, (old, new) in log.changes.items()},
                        "created_at": log.created_at,
                    }
                    for log in page.items
                ],
                "total": page.total,
                "limit": query.limit,
                "offset": query.offset,
            }
        )
