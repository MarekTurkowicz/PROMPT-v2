from django.urls import path

from app.notification.adapter.inbound.django.notification_view import (
    MarkAllNotificationsAsReadView,
    MarkNotificationsView,
    NotificationView,
    UnreadNotificationCountView,
)
from app.shared.adapter.inbound.django.container import get_container

container = get_container()

urlpatterns = [
    path(
        "organizations/<int:organization_id>/notifications/",
        NotificationView.as_view(get_notification_list=container.get_notification_list),
        name="get-notification-list",
    ),
    path(
        "organizations/<int:organization_id>/notifications/unread-count/",
        UnreadNotificationCountView.as_view(
            get_unread_notification_count=container.get_unread_notification_count
        ),
        name="get-unread-notification-count",
    ),
    path(
        "organizations/<int:organization_id>/notifications/mark/",
        MarkNotificationsView.as_view(mark_notifications=container.mark_notifications),
        name="mark-notifications",
    ),
    path(
        "organizations/<int:organization_id>/notifications/mark-all-as-read/",
        MarkAllNotificationsAsReadView.as_view(
            mark_all_notifications_as_read=container.mark_all_notifications_as_read
        ),
        name="mark-all-notifications-as-read",
    ),
]
