from rest_framework import serializers

from app.finance.core.ports.api.queries.get_organization_funding_list_query import (
    GetOrganizationFundingListQuery,
)
from app.shared.core.domain.constants import (
    PAGE_OFFSET_MIN,
    PAGE_SIZE_DEFAULT,
    PAGE_SIZE_MAX,
    PAGE_SIZE_MIN,
)


class GetOrganizationFundingListDeserializer(serializers.Serializer[GetOrganizationFundingListQuery]):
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

    def create_query(self, organization_id: int) -> GetOrganizationFundingListQuery:
        data = self.validated_data
        return GetOrganizationFundingListQuery(
            organization_id=organization_id,
            limit=data["limit"],
            offset=data["offset"],
        )
