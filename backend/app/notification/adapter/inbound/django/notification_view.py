from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from app.notification.adapter.inbound.django.serializers.get_notification_list_deserializer import (
    GetNotificationListDeserializer,
)
from app.notification.adapter.inbound.django.serializers.mark_notifications_deserializer import (
    MarkNotificationsDeserializer,
)
from app.notification.core.ports.api.commands.mark_all_notifications_as_read_command import (
    MarkAllNotificationsAsReadCommand,
)
from app.notification.core.ports.api.get_notification_list_port import GetNotificationListPort
from app.notification.core.ports.api.get_unread_notification_count_port import (
    GetUnreadNotificationCountPort,
)
from app.notification.core.ports.api.mark_all_notifications_as_read_port import MarkAllNotificationsAsReadPort
from app.notification.core.ports.api.mark_notifications_port import MarkNotificationsPort
from app.notification.core.ports.api.queries.get_unread_notification_count_query import (
    GetUnreadNotificationCountQuery,
)
from app.shared.adapter.inbound.django.actor import get_actor


class NotificationView(APIView):
    get_notification_list: GetNotificationListPort = None  # type: ignore[assignment]  # set via as_view()

    def get(self, request: Request, organization_id: int, *args: object, **kwargs: object) -> Response:
        serializer = GetNotificationListDeserializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        query = serializer.create_query(organization_id)
        page = self.get_notification_list.execute(get_actor(request), query)
        return Response(
            {
                "items": [
                    {
                        "id": item.notification.id,
                        "template": item.template,
                        "entity_type": item.activity_log_entry.entity_type.value,
                        "entity_id": item.activity_log_entry.entity_id,
                        "action": item.activity_log_entry.action.value,
                        "actor_id": item.activity_log_entry.actor_id,
                        "created_at": item.activity_log_entry.created_at,
                        "params": dict(item.notification.content),
                        "read_at": item.notification.read_at,
                    }
                    for item in page.items
                ],
                "total": page.total,
                "limit": query.limit,
                "offset": query.offset,
            }
        )


class UnreadNotificationCountView(APIView):
    get_unread_notification_count: GetUnreadNotificationCountPort = None  # type: ignore[assignment]  # set via as_view()

    def get(self, request: Request, organization_id: int, *args: object, **kwargs: object) -> Response:
        count = self.get_unread_notification_count.execute(
            get_actor(request), GetUnreadNotificationCountQuery(organization_id)
        )
        return Response({"count": count})


class MarkNotificationsView(APIView):
    mark_notifications: MarkNotificationsPort = None  # type: ignore[assignment]  # set via as_view()

    def post(self, request: Request, organization_id: int, *args: object, **kwargs: object) -> Response:
        serializer = MarkNotificationsDeserializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ids = self.mark_notifications.execute(get_actor(request), serializer.create_command(organization_id))
        return Response({"ids": ids})


class MarkAllNotificationsAsReadView(APIView):
    mark_all_notifications_as_read: MarkAllNotificationsAsReadPort = None  # type: ignore[assignment]  # set via as_view()

    def post(self, request: Request, organization_id: int, *args: object, **kwargs: object) -> Response:
        count = self.mark_all_notifications_as_read.execute(
            get_actor(request), MarkAllNotificationsAsReadCommand(organization_id)
        )
        return Response({"count": count})
