from rest_framework import serializers

from app.notification.core.domain.enums.notification_action_enum import NotificationActionEnum
from app.notification.core.ports.api.commands.mark_all_notifications_command import (
    MarkAllNotificationsCommand,
)
from app.notification.core.ports.api.commands.mark_notifications_command import (
    MarkNotificationsCommand,
)
from app.shared.core.domain.constants import PAGE_SIZE_MAX

ACTIONS_FOR_CHOSEN = [NotificationActionEnum.READ.value, NotificationActionEnum.UNREAD.value]
ACTIONS_FOR_ALL = [
    NotificationActionEnum.SEEN.value,
    NotificationActionEnum.UNSEEN.value,
    NotificationActionEnum.READ.value,
]


class MarkNotificationsDeserializer(serializers.Serializer[MarkNotificationsCommand]):
    ids = serializers.ListField(
        child=serializers.IntegerField(min_value=1), allow_empty=False, max_length=PAGE_SIZE_MAX
    )
    action = serializers.ChoiceField(choices=ACTIONS_FOR_CHOSEN)

    def create_command(self, organization_id: int) -> MarkNotificationsCommand:
        data = self.validated_data
        return MarkNotificationsCommand(
            organization_id=organization_id,
            notification_ids=frozenset(data["ids"]),
            action=NotificationActionEnum(data["action"]),
        )


class MarkAllNotificationsDeserializer(serializers.Serializer[MarkAllNotificationsCommand]):
    action = serializers.ChoiceField(choices=ACTIONS_FOR_ALL)

    def create_command(self, organization_id: int) -> MarkAllNotificationsCommand:
        return MarkAllNotificationsCommand(
            organization_id=organization_id, action=NotificationActionEnum(self.validated_data["action"])
        )
