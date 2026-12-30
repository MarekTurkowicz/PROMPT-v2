from app.access.core.domain.enums.permission_enum import PermissionEnum

EMAIL_LOWERCASE = True
EMAIL_MAX_LENGTH = 254

# Every active member holds these in their organization, whatever their roles.
MEMBER_BASELINE_PERMISSIONS = frozenset(
    {
        PermissionEnum.GET_OWN_MEMBER_PROFILE,
        PermissionEnum.UPDATE_OWN_MEMBER_PROFILE,
    }
)
