from app.organization.adapter.outbound.relational_db.models.member_group import (
    MemberGroup as MemberGroupModel,
)
from app.organization.core.domain.entities.member_group import MemberGroup as MemberGroupEntity
from app.shared.core.ports.spi.db.base_mapper import BaseMapper


class MemberGroupMapper(BaseMapper[MemberGroupModel, MemberGroupEntity]):
    @staticmethod
    def to_entity(model: MemberGroupModel) -> MemberGroupEntity:
        return MemberGroupEntity(
            id=model.pk,
            organization_id=model.organization_id,
            parent_id=model.parent_id,
            name=model.name,
            description=model.description,
            created_at=model.created_at,
        )

    @staticmethod
    def to_model(entity: MemberGroupEntity) -> MemberGroupModel:
        model = MemberGroupModel(
            organization_id=entity.organization_id,
            parent_id=entity.parent_id,
            name=entity.name,
            description=entity.description,
        )
        if entity.id is not None:
            model.pk = entity.id
        if entity.created_at is not None:
            model.created_at = entity.created_at
        return model
