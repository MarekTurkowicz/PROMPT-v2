from rest_framework import serializers

from app.task.core.domain.constants import (
    DEFAULT_TASK_LIST_LIMIT_VALUE,
    TASK_LIST_LIMIT_MAX,
    TASK_LIST_LIMIT_MIN,
    TASK_LIST_OFFSET_MIN,
)
from app.task.core.ports.api.queries.list_organization_tasks_query import (
    ListOrganizationTasksQuery,
)


class ListOrganizationTasksDeserializer(serializers.Serializer[ListOrganizationTasksQuery]):
    project_id = serializers.IntegerField(required=False, min_value=1)
    overdue = serializers.BooleanField(required=False)
    limit = serializers.IntegerField(
        required=False,
        min_value=TASK_LIST_LIMIT_MIN,
        max_value=TASK_LIST_LIMIT_MAX,
        default=DEFAULT_TASK_LIST_LIMIT_VALUE,
    )
    offset = serializers.IntegerField(
        required=False, min_value=TASK_LIST_OFFSET_MIN, default=TASK_LIST_OFFSET_MIN
    )

    def create_query(self, organization_id: int) -> ListOrganizationTasksQuery:
        data = self.validated_data
        return ListOrganizationTasksQuery(
            organization_id=organization_id,
            project_id=data.get("project_id"),
            overdue=data.get("overdue"),
            limit=data["limit"],
            offset=data["offset"],
        )
