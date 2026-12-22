from rest_framework import serializers

from app.organization.core.domain.enums.member_status import MemberStatus
from app.organization.core.ports.api.queries.get_organization_member_list_query import (
    GetOrganizationMemberListQuery,
)
from app.shared.core.domain.constants import (
    PAGE_OFFSET_MIN,
    PAGE_SIZE_DEFAULT,
    PAGE_SIZE_MAX,
    PAGE_SIZE_MIN,
    SEARCH_MAX_LENGTH,
)


class GetOrganizationMemberListDeserializer(serializers.Serializer[GetOrganizationMemberListQuery]):
    search = serializers.CharField(required=False, allow_blank=True, max_length=SEARCH_MAX_LENGTH)
    status = serializers.ChoiceField(choices=[status.value for status in MemberStatus], required=False)
    limit = serializers.IntegerField(
        required=False,
        min_value=PAGE_SIZE_MIN,
        max_value=PAGE_SIZE_MAX,
        default=PAGE_SIZE_DEFAULT,
    )
    offset = serializers.IntegerField(required=False, min_value=PAGE_OFFSET_MIN, default=PAGE_OFFSET_MIN)

    def create_query(self, organization_id: int) -> GetOrganizationMemberListQuery:
        data = self.validated_data
        status = data.get("status")
        return GetOrganizationMemberListQuery(
            organization_id=organization_id,
            search=data.get("search") or None,
            status=None if status is None else MemberStatus(status),
            limit=data["limit"],
            offset=data["offset"],
        )
