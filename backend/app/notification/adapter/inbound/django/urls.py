from django.urls import path

from app.notification.adapter.inbound.django.notification_view import (
    MarkAllNotificationsAsReadView,
    MarkAllNotificationsAsSeenView,
    MarkAllNotificationsAsUnseenView,
    MarkNotificationAsReadView,
    MarkNotificationAsUnreadView,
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
        "organizations/<int:organization_id>/notifications/seen-all/",
        MarkAllNotificationsAsSeenView.as_view(
            mark_all_notifications_as_seen=container.mark_all_notifications_as_seen
        ),
        name="mark-all-notifications-as-seen",
    ),
    path(
        "organizations/<int:organization_id>/notifications/unseen-all/",
        MarkAllNotificationsAsUnseenView.as_view(
            mark_all_notifications_as_unseen=container.mark_all_notifications_as_unseen
        ),
        name="mark-all-notifications-as-unseen",
    ),
    path(
        "organizations/<int:organization_id>/notifications/<int:notification_id>/read/",
        MarkNotificationAsReadView.as_view(mark_notification_as_read=container.mark_notification_as_read),
        name="mark-notification-as-read",
    ),
    path(
        "organizations/<int:organization_id>/notifications/<int:notification_id>/unread/",
        MarkNotificationAsUnreadView.as_view(
            mark_notification_as_unread=container.mark_notification_as_unread
        ),
        name="mark-notification-as-unread",
    ),
    path(
        "organizations/<int:organization_id>/notifications/read-all/",
        MarkAllNotificationsAsReadView.as_view(
            mark_all_notifications_as_read=container.mark_all_notifications_as_read
        ),
        name="mark-all-notifications-as-read",
    ),
]
