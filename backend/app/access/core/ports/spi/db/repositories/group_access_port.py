from typing import Protocol

from app.access.core.domain.enums.permission_enum import PermissionEnum


class GroupAccessPort(Protocol):
    def get_group_permissions(self, organization_id: int, group_id: int) -> frozenset[PermissionEnum]:
        """Organization-wide permissions of the group's members, including inherited ones."""
