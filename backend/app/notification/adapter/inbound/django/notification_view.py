from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from app.notification.adapter.inbound.django.serializers.get_notification_list_deserializer import (
    GetNotificationListDeserializer,
)
from app.notification.core.ports.api.get_notification_list_port import GetNotificationListPort
from app.notification.core.ports.api.get_unseen_notification_count_port import (
    GetUnseenNotificationCountPort,
)
from app.notification.core.ports.api.mark_all_notifications_as_read_port import MarkAllNotificationsAsReadPort
from app.notification.core.ports.api.mark_all_notifications_as_seen_port import MarkAllNotificationsAsSeenPort
from app.notification.core.ports.api.mark_all_notifications_as_unseen_port import (
    MarkAllNotificationsAsUnseenPort,
)
from app.notification.core.ports.api.mark_notification_as_read_port import MarkNotificationAsReadPort
from app.notification.core.ports.api.mark_notification_as_unread_port import MarkNotificationAsUnreadPort
from app.notification.core.ports.api.queries.get_unseen_notification_count_query import (
    GetUnseenNotificationCountQuery,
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
                        "seen_at": item.notification.seen_at,
                        "read_at": item.notification.read_at,
                    }
                    for item in page.items
                ],
                "total": page.total,
                "limit": query.limit,
                "offset": query.offset,
            }
        )


class UnseenNotificationCountView(APIView):
    get_unseen_notification_count: GetUnseenNotificationCountPort = None  # type: ignore[assignment]  # set via as_view()

    def get(self, request: Request, organization_id: int, *args: object, **kwargs: object) -> Response:
        count = self.get_unseen_notification_count.execute(
            get_actor(request), GetUnseenNotificationCountQuery(organization_id)
        )
        return Response({"count": count})


class MarkAllNotificationsAsSeenView(APIView):
    mark_all_notifications_as_seen: MarkAllNotificationsAsSeenPort = None  # type: ignore[assignment]  # set via as_view()

    def post(self, request: Request, organization_id: int, *args: object, **kwargs: object) -> Response:
        self.mark_all_notifications_as_seen.execute(get_actor(request), organization_id)
        return Response(status=status.HTTP_204_NO_CONTENT)


class MarkAllNotificationsAsUnseenView(APIView):
    mark_all_notifications_as_unseen: MarkAllNotificationsAsUnseenPort = None  # type: ignore[assignment]  # set via as_view()

    def post(self, request: Request, organization_id: int, *args: object, **kwargs: object) -> Response:
        self.mark_all_notifications_as_unseen.execute(get_actor(request), organization_id)
        return Response(status=status.HTTP_204_NO_CONTENT)


class MarkNotificationAsReadView(APIView):
    mark_notification_as_read: MarkNotificationAsReadPort = None  # type: ignore[assignment]  # set via as_view()

    def post(
        self, request: Request, organization_id: int, notification_id: int, *args: object, **kwargs: object
    ) -> Response:
        self.mark_notification_as_read.execute(get_actor(request), organization_id, notification_id)
        return Response(status=status.HTTP_204_NO_CONTENT)


class MarkNotificationAsUnreadView(APIView):
    mark_notification_as_unread: MarkNotificationAsUnreadPort = None  # type: ignore[assignment]  # set via as_view()

    def post(
        self, request: Request, organization_id: int, notification_id: int, *args: object, **kwargs: object
    ) -> Response:
        self.mark_notification_as_unread.execute(get_actor(request), organization_id, notification_id)
        return Response(status=status.HTTP_204_NO_CONTENT)


class MarkAllNotificationsAsReadView(APIView):
    mark_all_notifications_as_read: MarkAllNotificationsAsReadPort = None  # type: ignore[assignment]  # set via as_view()

    def post(self, request: Request, organization_id: int, *args: object, **kwargs: object) -> Response:
        self.mark_all_notifications_as_read.execute(get_actor(request), organization_id)
        return Response(status=status.HTTP_204_NO_CONTENT)
