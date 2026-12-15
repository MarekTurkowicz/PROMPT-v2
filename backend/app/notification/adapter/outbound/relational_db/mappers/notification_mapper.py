from app.notification.adapter.outbound.relational_db.models.notification import (
    Notification as NotificationModel,
)
from app.notification.core.domain.entities.notification import (
    Notification as NotificationEntity,
)
from app.notification.core.domain.enums.notification_reason_enum import NotificationReasonEnum
from app.shared.core.ports.spi.db.base_mapper import BaseMapper


class NotificationMapper(BaseMapper[NotificationModel, NotificationEntity]):
    @staticmethod
    def to_entity(model: NotificationModel) -> NotificationEntity:
        return NotificationEntity(
            id=model.pk,
            activity_log_entry_id=model.activity_log_entry_id,
            recipient_id=model.recipient_id,
            reason=NotificationReasonEnum(model.reason),
            content=model.content,
            seen_at=model.seen_at,
            read_at=model.read_at,
            created_at=model.created_at,
        )

    @staticmethod
    def to_model(entity: NotificationEntity) -> NotificationModel:
        model = NotificationModel(
            activity_log_entry_id=entity.activity_log_entry_id,
            recipient_id=entity.recipient_id,
            reason=entity.reason.value,
            content=dict(entity.content),
            seen_at=entity.seen_at,
            read_at=entity.read_at,
        )
        if entity.id is not None:
            model.pk = entity.id
        return model
