from rest_framework import serializers

from app.annotation.core.ports.api.queries.get_comment_list_query import GetCommentListQuery
from app.shared.core.domain.constants import (
    PAGE_OFFSET_MIN,
    PAGE_SIZE_DEFAULT,
    PAGE_SIZE_MAX,
    PAGE_SIZE_MIN,
)


class GetCommentListDeserializer(serializers.Serializer[GetCommentListQuery]):
    limit = serializers.IntegerField(
        required=False,
        min_value=PAGE_SIZE_MIN,
        max_value=PAGE_SIZE_MAX,
        default=PAGE_SIZE_DEFAULT,
    )
    offset = serializers.IntegerField(
        required=False,
        min_value=PAGE_OFFSET_MIN,
        default=PAGE_OFFSET_MIN,
    )

    def create_query(
        self, organization_id: int, task_id: int | None, project_id: int | None
    ) -> GetCommentListQuery:
        data = self.validated_data
        return GetCommentListQuery(
            organization_id=organization_id,
            task_id=task_id,
            project_id=project_id,
            limit=data["limit"],
            offset=data["offset"],
        )
