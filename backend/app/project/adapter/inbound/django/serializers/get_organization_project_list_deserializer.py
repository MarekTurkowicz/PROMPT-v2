from rest_framework import serializers

from app.project.core.ports.api.queries.get_organization_project_list_query import (
    GetOrganizationProjectListQuery,
)
from app.shared.core.domain.constants import (
    PAGE_OFFSET_MIN,
    PAGE_SIZE_DEFAULT,
    PAGE_SIZE_MAX,
    PAGE_SIZE_MIN,
)


class GetOrganizationProjectListDeserializer(serializers.Serializer[GetOrganizationProjectListQuery]):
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

    def create_query(self, organization_id: int) -> GetOrganizationProjectListQuery:
        data = self.validated_data
        return GetOrganizationProjectListQuery(
            organization_id=organization_id,
            limit=data["limit"],
            offset=data["offset"],
        )
