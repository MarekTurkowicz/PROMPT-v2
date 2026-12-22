from django.db import connection

from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.access.core.ports.spi.db.repositories.group_access_port import GroupAccessPort

# Only organization-wide grants (project_id IS NULL) count; UNION in the recursive part stops on group cycles.
GROUP_PERMISSIONS_QUERY = """
WITH RECURSIVE
group_chain AS (
    SELECT g.id, g.parent_id
    FROM member_group AS g
    WHERE g.id = %(group_id)s AND g.organization_id = %(organization_id)s
    UNION
    SELECT parent.id, parent.parent_id
    FROM member_group AS parent
    JOIN group_chain AS child ON child.parent_id = parent.id
)
SELECT DISTINCT permission
FROM role_assignment AS ra
JOIN role AS r ON r.id = ra.role_id AND r.organization_id = %(organization_id)s
CROSS JOIN LATERAL UNNEST(r.permissions) AS permission
WHERE ra.project_id IS NULL
  AND ra.group_id IN (SELECT id FROM group_chain)
"""

KNOWN_PERMISSIONS = frozenset(PermissionEnum)


class GroupAccessRepository(GroupAccessPort):
    def get_group_permissions(self, organization_id: int, group_id: int) -> frozenset[PermissionEnum]:
        with connection.cursor() as cursor:
            params = {"organization_id": organization_id, "group_id": group_id}
            cursor.execute(GROUP_PERMISSIONS_QUERY, params)
            codes = {row[0] for row in cursor.fetchall()}
        return frozenset(PermissionEnum(code) for code in codes if code in KNOWN_PERMISSIONS)
