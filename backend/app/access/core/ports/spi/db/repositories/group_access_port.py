from typing import Protocol

from app.access.core.domain.enums.permission_enum import PermissionEnum


class GroupAccessPort(Protocol):
    def get_group_permissions(self, organization_id: int, group_id: int) -> frozenset[PermissionEnum]:
        """Permissions of the group's roles in the organization or any project, inherited ones included."""
