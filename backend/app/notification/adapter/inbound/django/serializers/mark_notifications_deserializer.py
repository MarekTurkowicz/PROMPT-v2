from rest_framework import serializers

from app.notification.core.domain.enums.notification_state_enum import NotificationStateEnum
from app.notification.core.ports.api.commands.mark_all_notifications_command import (
    MarkAllNotificationsCommand,
)
from app.notification.core.ports.api.commands.mark_notifications_command import (
    MarkNotificationsCommand,
)
from app.shared.core.domain.constants import PAGE_SIZE_MAX

STATES_FOR_CHOSEN = [NotificationStateEnum.READ.value, NotificationStateEnum.UNREAD.value]
STATES_FOR_ALL = [
    NotificationStateEnum.SEEN.value,
    NotificationStateEnum.UNSEEN.value,
    NotificationStateEnum.READ.value,
]


class MarkNotificationsDeserializer(serializers.Serializer[MarkNotificationsCommand]):
    ids = serializers.ListField(
        child=serializers.IntegerField(min_value=1), allow_empty=False, max_length=PAGE_SIZE_MAX
    )
    state = serializers.ChoiceField(choices=STATES_FOR_CHOSEN)

    def create_command(self, organization_id: int) -> MarkNotificationsCommand:
        data = self.validated_data
        return MarkNotificationsCommand(
            organization_id=organization_id,
            notification_ids=frozenset(data["ids"]),
            state=NotificationStateEnum(data["state"]),
        )


class MarkAllNotificationsDeserializer(serializers.Serializer[MarkAllNotificationsCommand]):
    state = serializers.ChoiceField(choices=STATES_FOR_ALL)

    def create_command(self, organization_id: int) -> MarkAllNotificationsCommand:
        return MarkAllNotificationsCommand(
            organization_id=organization_id, state=NotificationStateEnum(self.validated_data["state"])
        )
