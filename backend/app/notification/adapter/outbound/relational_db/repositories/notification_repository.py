from datetime import datetime

from django.db.models import Value
from django.db.models.functions import Coalesce

from app.activity.adapter.outbound.relational_db.mappers.activity_log_mapper import ActivityLogMapper
from app.notification.adapter.outbound.relational_db.mappers.notification_mapper import (
    NotificationMapper,
)
from app.notification.adapter.outbound.relational_db.models.notification import (
    Notification as NotificationModel,
)
from app.notification.core.domain.entities.notification import (
    Notification as NotificationEntity,
)
from app.notification.core.domain.notification_list import NotificationListItem, NotificationListPage
from app.notification.core.ports.spi.db.repositories.notification_port import (
    NotificationPort,
)


class NotificationRepository(NotificationPort):
    def create_notification(self, notification: NotificationEntity) -> NotificationEntity:
        model = NotificationMapper.to_model(notification)
        model.save()
        return NotificationMapper.to_entity(model)

    def get_notifications_list(self, member_id: int, limit: int, offset: int) -> NotificationListPage:
        models = NotificationModel.objects.filter(recipient_id=member_id)
        total = models.count()
        page = models.select_related("activity_log_entry").order_by("-activity_log_entry__created_at", "-id")[
            offset : offset + limit
        ]
        return NotificationListPage(
            items=tuple(
                NotificationListItem(
                    notification=NotificationMapper.to_entity(model),
                    activity_log_entry=ActivityLogMapper.to_entity(model.activity_log_entry),
                )
                for model in page
            ),
            total=total,
        )

    def get_unseen_notifications_count(self, member_id: int) -> int:
        return NotificationModel.objects.filter(recipient_id=member_id, seen_at__isnull=True).count()

    def mark_all_notifications_as_seen(self, member_id: int, seen_at: datetime) -> int:
        return NotificationModel.objects.filter(recipient_id=member_id, seen_at__isnull=True).update(
            seen_at=seen_at
        )

    def mark_all_notifications_as_unseen(self, member_id: int) -> int:
        return NotificationModel.objects.filter(
            recipient_id=member_id, seen_at__isnull=False, read_at__isnull=True
        ).update(seen_at=None)

    def mark_notification_as_read(self, member_id: int, notification_id: int, read_at: datetime) -> bool:
        updated = NotificationModel.objects.filter(pk=notification_id, recipient_id=member_id).update(
            read_at=Coalesce("read_at", Value(read_at)), seen_at=Coalesce("seen_at", Value(read_at))
        )
        return updated == 1

    def mark_notification_as_unread(self, member_id: int, notification_id: int) -> bool:
        updated = NotificationModel.objects.filter(pk=notification_id, recipient_id=member_id).update(
            read_at=None
        )
        return updated == 1

    def mark_all_notifications_as_read(self, member_id: int, read_at: datetime) -> int:
        return NotificationModel.objects.filter(recipient_id=member_id, read_at__isnull=True).update(
            read_at=read_at, seen_at=Coalesce("seen_at", Value(read_at))
        )
