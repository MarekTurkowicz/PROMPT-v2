from collections.abc import Sequence

from app.notification.adapter.outbound.relational_db.mappers.notification_mapper import (
    NotificationMapper,
)
from app.notification.adapter.outbound.relational_db.models.notification import (
    Notification as NotificationModel,
)
from app.notification.core.domain.entities.notification import (
    Notification as NotificationEntity,
)
from app.notification.core.ports.spi.db.repositories.notification_port import (
    NotificationPort,
)

BULK_CREATE_BATCH_SIZE = 500


class NotificationRepository(NotificationPort):
    def create_many_notifications_in_one_query(
        self, notifications: Sequence[NotificationEntity]
    ) -> list[NotificationEntity]:
        models = [NotificationMapper.to_model(notification) for notification in notifications]
        for model in models:
            model.pk = None
        created = NotificationModel.objects.bulk_create(models, batch_size=BULK_CREATE_BATCH_SIZE)
        return [NotificationMapper.to_entity(model) for model in created]
