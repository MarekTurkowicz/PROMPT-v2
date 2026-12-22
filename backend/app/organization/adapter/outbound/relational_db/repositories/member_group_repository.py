from django.db import DatabaseError, IntegrityError, connection, transaction
from django.db.models import ProtectedError

from app.organization.adapter.outbound.relational_db.mappers.member_group_mapper import (
    MemberGroupMapper,
)
from app.organization.adapter.outbound.relational_db.models.member_group import (
    GROUP_NAME_UNIQUE_CONSTRAINT,
)
from app.organization.adapter.outbound.relational_db.models.member_group import (
    MemberGroup as MemberGroupModel,
)
from app.organization.adapter.outbound.relational_db.models.member_group_member import (
    MemberGroupMember,
)
from app.organization.core.domain.entities.member_group import MemberGroup as MemberGroupEntity
from app.organization.core.domain.exceptions import (
    GroupHasSubgroupsError,
    GroupNameDuplicationError,
    GroupNotFoundError,
)
from app.organization.core.ports.spi.db.repositories.member_group_port import MemberGroupPort

MODEL_FIELDS = {"name": "name", "description": "description", "parent_id": "parent"}

# RETURNING gives only the rows this request changed, so concurrent requests never report the same member.
ADD_MEMBERS_QUERY = """
INSERT INTO member_group_member (group_id, member_id, added_at)
SELECT %(group_id)s, member_id, NOW() FROM UNNEST(%(member_ids)s::bigint[]) AS member_id
ON CONFLICT DO NOTHING
RETURNING member_id
"""
REMOVE_MEMBERS_QUERY = """
DELETE FROM member_group_member
WHERE group_id = %(group_id)s AND member_id = ANY(%(member_ids)s::bigint[])
RETURNING member_id
"""


class MemberGroupRepository(MemberGroupPort):
    def get_groups_for_organization(self, organization_id: int) -> list[MemberGroupEntity]:
        models = MemberGroupModel.objects.filter(organization_id=organization_id).order_by("name", "id")
        return [MemberGroupMapper.to_entity(model) for model in models]

    def get_by_id(self, organization_id: int, group_id: int) -> MemberGroupEntity | None:
        model = MemberGroupModel.objects.filter(pk=group_id, organization_id=organization_id).first()
        return None if model is None else MemberGroupMapper.to_entity(model)

    def exists_by_name(self, organization_id: int, name: str, exclude_group_id: int | None = None) -> bool:
        queryset = MemberGroupModel.objects.filter(organization_id=organization_id, name=name)
        if exclude_group_id is not None:
            queryset = queryset.exclude(pk=exclude_group_id)
        return queryset.exists()

    def has_subgroups(self, group_id: int) -> bool:
        return MemberGroupModel.objects.filter(parent_id=group_id).exists()

    def create_obj(self, group: MemberGroupEntity) -> MemberGroupEntity:
        model = MemberGroupMapper.to_model(group)
        model.pk = None
        _save_with_unique_name(model, force_insert=True)
        return MemberGroupMapper.to_entity(model)

    def update_obj(self, group: MemberGroupEntity, fields: frozenset[str]) -> MemberGroupEntity:
        model = MemberGroupMapper.to_model(group)
        update_fields = [MODEL_FIELDS[field] for field in sorted(fields)]
        _save_with_unique_name(model, update_fields=update_fields)
        return MemberGroupMapper.to_entity(MemberGroupModel.objects.get(pk=model.pk))

    def delete_by_id(self, group_id: int) -> None:
        try:
            MemberGroupModel.objects.filter(pk=group_id).delete()
        except ProtectedError as error:
            raise GroupHasSubgroupsError(group_id) from error

    def get_member_ids(self, group_id: int, among: frozenset[int] | None = None) -> frozenset[int]:
        queryset = MemberGroupMember.objects.filter(group_id=group_id)
        if among is not None:
            queryset = queryset.filter(member_id__in=among)
        return frozenset(queryset.values_list("member_id", flat=True))

    def add_members(self, group_id: int, member_ids: frozenset[int]) -> frozenset[int]:
        try:
            with transaction.atomic(), connection.cursor() as cursor:
                cursor.execute(ADD_MEMBERS_QUERY, {"group_id": group_id, "member_ids": sorted(member_ids)})
                return frozenset(row[0] for row in cursor.fetchall())
        except IntegrityError as error:
            if not MemberGroupModel.objects.filter(pk=group_id).exists():
                raise GroupNotFoundError(group_id) from error
            raise

    def remove_members(self, group_id: int, member_ids: frozenset[int]) -> frozenset[int]:
        with connection.cursor() as cursor:
            cursor.execute(REMOVE_MEMBERS_QUERY, {"group_id": group_id, "member_ids": sorted(member_ids)})
            return frozenset(row[0] for row in cursor.fetchall())


# The check in the use case can lose a race with another request; the database constraint is the last guard.
def _save_with_unique_name(
    model: MemberGroupModel, force_insert: bool = False, update_fields: list[str] | None = None
) -> None:
    try:
        with transaction.atomic():
            model.save(force_insert=force_insert, update_fields=update_fields)
    except IntegrityError as error:
        if GROUP_NAME_UNIQUE_CONSTRAINT in str(error):
            raise GroupNameDuplicationError(model.name) from error
        if "foreign key" in str(error).lower() and model.parent_id is not None:
            raise GroupNotFoundError(model.parent_id) from error
        raise
    except DatabaseError as error:
        if update_fields is not None and not MemberGroupModel.objects.filter(pk=model.pk).exists():
            raise GroupNotFoundError(model.pk) from error
        raise
