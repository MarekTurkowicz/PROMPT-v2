from typing import Any

from rest_framework import serializers

from app.organization.core.domain.constants import (
    MEMBER_AVATAR_URL_MAX_LENGTH,
    MEMBER_EMAIL_MAX_LENGTH,
    MEMBER_JOB_TITLE_MAX_LENGTH,
    MEMBER_PHONE_MAX_LENGTH,
)
from app.organization.core.ports.api.commands.member_profile_changes import MemberProfileChanges


class UpdateMemberProfileDeserializer(serializers.Serializer[MemberProfileChanges]):
    email = serializers.EmailField(
        required=False, allow_null=True, allow_blank=True, max_length=MEMBER_EMAIL_MAX_LENGTH
    )
    phone = serializers.CharField(
        required=False, allow_null=True, allow_blank=True, max_length=MEMBER_PHONE_MAX_LENGTH
    )
    job_title = serializers.CharField(
        required=False, allow_null=True, allow_blank=True, max_length=MEMBER_JOB_TITLE_MAX_LENGTH
    )
    avatar_url = serializers.URLField(
        required=False, allow_null=True, allow_blank=True, max_length=MEMBER_AVATAR_URL_MAX_LENGTH
    )

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        if not attrs:
            raise serializers.ValidationError("At least one field is required.")
        return {field: value if value else None for field, value in attrs.items()}

    def create_changes(self) -> MemberProfileChanges:
        return MemberProfileChanges(**self.validated_data)
