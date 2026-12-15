from django.urls import path

from app.notification.adapter.inbound.django.notification_view import (
    MarkAllNotificationsView,
    MarkNotificationsView,
    NotificationView,
    UnseenNotificationCountView,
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
        "organizations/<int:organization_id>/notifications/unseen-count/",
        UnseenNotificationCountView.as_view(
            get_unseen_notification_count=container.get_unseen_notification_count
        ),
        name="get-unseen-notification-count",
    ),
    path(
        "organizations/<int:organization_id>/notifications/mark/",
        MarkNotificationsView.as_view(mark_notifications=container.mark_notifications),
        name="mark-notifications",
    ),
    path(
        "organizations/<int:organization_id>/notifications/mark-all/",
        MarkAllNotificationsView.as_view(mark_all_notifications=container.mark_all_notifications),
        name="mark-all-notifications",
    ),
]
