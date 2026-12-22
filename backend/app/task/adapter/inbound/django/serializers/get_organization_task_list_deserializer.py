from rest_framework import serializers

from app.shared.core.domain.constants import (
    PAGE_OFFSET_MIN,
    PAGE_SIZE_DEFAULT,
    PAGE_SIZE_MAX,
    PAGE_SIZE_MIN,
)
from app.task.core.ports.api.queries.get_organization_task_list_query import (
    GetOrganizationTaskListQuery,
)


class GetOrganizationTaskListDeserializer(serializers.Serializer[GetOrganizationTaskListQuery]):
    project_id = serializers.IntegerField(required=False, min_value=1)
    overdue = serializers.BooleanField(required=False)
    without_status = serializers.BooleanField(required=False, default=False)
    limit = serializers.IntegerField(
        required=False,
        min_value=PAGE_SIZE_MIN,
        max_value=PAGE_SIZE_MAX,
        default=PAGE_SIZE_DEFAULT,
    )
    offset = serializers.IntegerField(required=False, min_value=PAGE_OFFSET_MIN, default=PAGE_OFFSET_MIN)

    def create_query(self, organization_id: int) -> GetOrganizationTaskListQuery:
        data = self.validated_data
        return GetOrganizationTaskListQuery(
            organization_id=organization_id,
            project_id=data.get("project_id"),
            overdue=data.get("overdue"),
            without_status=data["without_status"],
            limit=data["limit"],
            offset=data["offset"],
        )
