from app.organization.core.domain.exceptions import GroupNotFoundError, InvalidGroupParentError
from app.organization.core.ports.spi.db.repositories.member_group_port import MemberGroupPort


def ensure_valid_parent(
    repository: MemberGroupPort, organization_id: int, parent_id: int | None, group_id: int | None = None
) -> None:
    if parent_id is None:
        return
    if parent_id == group_id:
        raise InvalidGroupParentError(parent_id, "a group cannot be its own parent.")
    parent = repository.get_by_id(organization_id, parent_id)
    if parent is None:
        raise GroupNotFoundError(parent_id)
    if group_id is None:
        return
    seen = {parent_id}
    ancestor_id = parent.parent_id
    while ancestor_id is not None and ancestor_id not in seen:
        if ancestor_id == group_id:
            raise InvalidGroupParentError(parent_id, "a group cannot be moved under its own subgroup.")
        seen.add(ancestor_id)
        ancestor = repository.get_by_id(organization_id, ancestor_id)
        ancestor_id = None if ancestor is None else ancestor.parent_id
