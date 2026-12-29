from rest_framework import serializers

from app.notification.core.domain.enums.notification_action_enum import NotificationActionEnum
from app.notification.core.ports.api.commands.mark_notifications_command import (
    MarkNotificationsCommand,
)
from app.shared.core.domain.constants import PAGE_SIZE_MAX


class MarkNotificationsDeserializer(serializers.Serializer[MarkNotificationsCommand]):
    ids = serializers.ListField(
        child=serializers.IntegerField(min_value=1), allow_empty=False, max_length=PAGE_SIZE_MAX
    )
    action = serializers.ChoiceField(choices=[action.value for action in NotificationActionEnum])

    def create_command(self, organization_id: int) -> MarkNotificationsCommand:
        data = self.validated_data
        return MarkNotificationsCommand(
            organization_id=organization_id,
            notification_ids=frozenset(data["ids"]),
            action=NotificationActionEnum(data["action"]),
        )
