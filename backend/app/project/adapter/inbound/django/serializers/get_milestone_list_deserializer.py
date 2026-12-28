from rest_framework import serializers

from app.project.core.ports.api.queries.get_milestone_list_query import GetMilestoneListQuery
from app.shared.core.domain.constants import (
    PAGE_OFFSET_MIN,
    PAGE_SIZE_DEFAULT,
    PAGE_SIZE_MAX,
    PAGE_SIZE_MIN,
)


class GetMilestoneListDeserializer(serializers.Serializer[GetMilestoneListQuery]):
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

    def create_query(self, organization_id: int, project_id: int) -> GetMilestoneListQuery:
        data = self.validated_data
        return GetMilestoneListQuery(
            organization_id=organization_id,
            project_id=project_id,
            limit=data["limit"],
            offset=data["offset"],
        )
