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
from app.notification.core.domain.notification_list import NotificationListItem
from app.notification.core.ports.spi.db.repositories.notification_port import (
    NotificationPort,
)
from app.shared.core.domain.entity_list_page import EntityListPage


class NotificationRepository(NotificationPort):
    def create_notification(self, notification: NotificationEntity) -> NotificationEntity:
        model = NotificationMapper.to_model(notification)
        model.save()
        return NotificationMapper.to_entity(model)

    def get_notifications_list(
        self, member_id: int, limit: int, offset: int
    ) -> EntityListPage[NotificationListItem]:
        models = NotificationModel.objects.filter(recipient_id=member_id)
        total = models.count()
        page = models.select_related("activity_log_entry").order_by("-activity_log_entry__created_at", "-id")[
            offset : offset + limit
        ]
        return EntityListPage(
            items=tuple(
                NotificationListItem(
                    notification=NotificationMapper.to_entity(model),
                    activity_log_entry=ActivityLogMapper.to_entity(model.activity_log_entry),
                )
                for model in page
            ),
            total=total,
        )

    def get_unread_notifications_count(self, member_id: int) -> int:
        return NotificationModel.objects.filter(recipient_id=member_id, read_at__isnull=True).count()

    def mark_notifications_as_read(
        self, member_id: int, notification_ids: frozenset[int], read_at: datetime
    ) -> list[int]:
        models = NotificationModel.objects.filter(recipient_id=member_id, pk__in=notification_ids)
        models.update(read_at=Coalesce("read_at", Value(read_at)))
        return sorted(models.values_list("pk", flat=True))

    def mark_notifications_as_unread(self, member_id: int, notification_ids: frozenset[int]) -> list[int]:
        models = NotificationModel.objects.filter(recipient_id=member_id, pk__in=notification_ids)
        models.update(read_at=None)
        return sorted(models.values_list("pk", flat=True))

    def mark_all_notifications_as_read(self, member_id: int, read_at: datetime) -> int:
        return NotificationModel.objects.filter(recipient_id=member_id, read_at__isnull=True).update(
            read_at=read_at
        )
