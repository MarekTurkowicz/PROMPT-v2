from app.organization.core.domain.entities.member_group import MemberGroup


def group_payload(group: MemberGroup) -> dict[str, object]:
    return {
        "id": group.id,
        "parent_id": group.parent_id,
        "name": group.name,
        "description": group.description,
        "created_at": None if group.created_at is None else group.created_at.isoformat(),
    }
