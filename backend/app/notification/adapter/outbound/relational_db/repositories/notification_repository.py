from app.notification.adapter.outbound.relational_db.mappers.notification_mapper import (
    NotificationMapper,
)
from app.notification.core.domain.entities.notification import (
    Notification as NotificationEntity,
)
from app.notification.core.ports.spi.db.repositories.notification_port import (
    NotificationPort,
)


class NotificationRepository(NotificationPort):
    def create_notification(self, notification: NotificationEntity) -> NotificationEntity:
        model = NotificationMapper.to_model(notification)
        model.save()
        return NotificationMapper.to_entity(model)
