from collections.abc import Set
from datetime import datetime

from django.db import transaction
from django.db.models import QuerySet, Value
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

    def mark_notifications_as_read(
        self, member_id: int, notification_ids: Set[int], read_at: datetime
    ) -> list[int]:
        return self._update_and_return_ids(
            NotificationModel.objects.filter(recipient_id=member_id, pk__in=notification_ids),
            read_at=Coalesce("read_at", Value(read_at)),
            seen_at=Coalesce("seen_at", Value(read_at)),
        )

    def mark_notifications_as_unread(self, member_id: int, notification_ids: Set[int]) -> list[int]:
        return self._update_and_return_ids(
            NotificationModel.objects.filter(recipient_id=member_id, pk__in=notification_ids), read_at=None
        )

    def mark_all_notifications_as_seen(self, member_id: int, seen_at: datetime) -> list[int]:
        return self._update_and_return_ids(
            NotificationModel.objects.filter(recipient_id=member_id, seen_at__isnull=True), seen_at=seen_at
        )

    def mark_all_notifications_as_unseen(self, member_id: int) -> list[int]:
        return self._update_and_return_ids(
            NotificationModel.objects.filter(
                recipient_id=member_id, seen_at__isnull=False, read_at__isnull=True
            ),
            seen_at=None,
        )

    def mark_all_notifications_as_read(self, member_id: int, read_at: datetime) -> list[int]:
        return self._update_and_return_ids(
            NotificationModel.objects.filter(recipient_id=member_id, read_at__isnull=True),
            read_at=read_at,
            seen_at=Coalesce("seen_at", Value(read_at)),
        )

    @staticmethod
    def _update_and_return_ids(models: QuerySet[NotificationModel], **changes: object) -> list[int]:
        # Without the lock, a concurrent change could make the selected rows no longer match the filter.
        with transaction.atomic():
            ids = sorted(models.select_for_update().values_list("pk", flat=True))
            NotificationModel.objects.filter(pk__in=ids).update(**changes)
        return ids
