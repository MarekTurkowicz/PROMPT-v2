from django.urls import path

from app.notification.adapter.inbound.django.notification_view import (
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
]
