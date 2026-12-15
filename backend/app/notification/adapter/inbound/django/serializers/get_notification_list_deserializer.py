from rest_framework import serializers

from app.notification.core.ports.api.queries.get_notification_list_query import (
    GetNotificationListQuery,
)
from app.shared.core.domain.constants import (
    PAGE_OFFSET_MIN,
    PAGE_SIZE_DEFAULT,
    PAGE_SIZE_MAX,
    PAGE_SIZE_MIN,
)


class GetNotificationListDeserializer(serializers.Serializer[GetNotificationListQuery]):
    limit = serializers.IntegerField(
        min_value=PAGE_SIZE_MIN, max_value=PAGE_SIZE_MAX, default=PAGE_SIZE_DEFAULT
    )
    offset = serializers.IntegerField(min_value=PAGE_OFFSET_MIN, default=PAGE_OFFSET_MIN)

    def create_query(self, organization_id: int) -> GetNotificationListQuery:
        data = self.validated_data
        return GetNotificationListQuery(
            organization_id=organization_id, limit=data["limit"], offset=data["offset"]
        )
