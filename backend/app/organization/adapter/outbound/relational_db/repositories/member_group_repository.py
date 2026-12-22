from django.db import DatabaseError, IntegrityError, transaction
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
from app.organization.core.domain.entities.member_group import MemberGroup as MemberGroupEntity
from app.organization.core.domain.exceptions import (
    GroupHasSubgroupsError,
    GroupNameDuplicationError,
    GroupNotFoundError,
)
from app.organization.core.ports.spi.db.repositories.member_group_port import MemberGroupPort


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

    def update_obj(self, group: MemberGroupEntity) -> MemberGroupEntity:
        model = MemberGroupMapper.to_model(group)
        _save_with_unique_name(model, force_update=True)
        return MemberGroupMapper.to_entity(model)

    def delete_by_id(self, group_id: int) -> None:
        try:
            MemberGroupModel.objects.filter(pk=group_id).delete()
        except ProtectedError as error:
            raise GroupHasSubgroupsError(group_id) from error


# The check in the use case can lose a race with another request; the database constraint is the last guard.
def _save_with_unique_name(
    model: MemberGroupModel, force_insert: bool = False, force_update: bool = False
) -> None:
    try:
        with transaction.atomic():
            model.save(force_insert=force_insert, force_update=force_update)
    except IntegrityError as error:
        if GROUP_NAME_UNIQUE_CONSTRAINT in str(error):
            raise GroupNameDuplicationError(model.name) from error
        if "foreign key" in str(error).lower() and model.parent_id is not None:
            raise GroupNotFoundError(model.parent_id) from error
        raise
    except DatabaseError as error:
        if force_update and not MemberGroupModel.objects.filter(pk=model.pk).exists():
            raise GroupNotFoundError(model.pk) from error
        raise
