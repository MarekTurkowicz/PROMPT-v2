from typing import Any

from rest_framework import serializers

from app.administration.core.ports.api.queries.get_admin_list_query import GetAdminListQuery
from app.shared.core.domain.constants import (
    PAGE_OFFSET_MIN,
    PAGE_SIZE_DEFAULT,
    PAGE_SIZE_MAX,
    PAGE_SIZE_MIN,
)


class GetAdminListDeserializer(serializers.Serializer[dict[str, Any]]):
    limit = serializers.IntegerField(
        min_value=PAGE_SIZE_MIN, max_value=PAGE_SIZE_MAX, default=PAGE_SIZE_DEFAULT
    )
    offset = serializers.IntegerField(min_value=PAGE_OFFSET_MIN, default=PAGE_OFFSET_MIN)

    def create_query(self) -> GetAdminListQuery:
        return GetAdminListQuery(
            limit=self.validated_data["limit"],
            offset=self.validated_data["offset"],
        )
