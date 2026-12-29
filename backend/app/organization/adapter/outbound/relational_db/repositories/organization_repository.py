from app.organization.adapter.outbound.relational_db.mappers.organization_mapper import (
    OrganizationMapper,
)
from app.organization.adapter.outbound.relational_db.models.organization import (
    Organization as OrganizationModel,
)
from app.organization.core.domain.entities.organization import (
    Organization as OrganizationEntity,
)
from app.organization.core.ports.spi.db.repositories.organization_port import (
    OrganizationPort,
)
from app.shared.core.domain.entity_list_page import EntityListPage


class OrganizationRepository(OrganizationPort):
    # def get_all(self) -> list[OrganizationEntity]:
    #     return list(
    #         OrganizationMapper.to_entity(organization_model)
    #         for organization_model in OrganizationModel.objects.all()
    #     )

    def get_all_ids(self) -> list[int]:
        return list(OrganizationModel.objects.values_list("pk", flat=True))

    def exists_by_tax_id(self, tax_id: str) -> bool:
        return OrganizationModel.objects.filter(tax_id=tax_id).exists()

    def get_by_id(self, organization_id: int) -> OrganizationEntity | None:
        try:
            model = OrganizationModel.objects.get(pk=organization_id)
        except OrganizationModel.DoesNotExist:
            return None
        return OrganizationMapper.to_entity(model)

    def create_obj(self, organization_entity: OrganizationEntity) -> OrganizationEntity:
        model = OrganizationMapper.to_model(organization_entity)
        model.pk = None
        # TODO Rozważyć try-catch integrity error
        model.save(force_insert=True)
        return OrganizationMapper.to_entity(model)

    def update_obj(self, organization_entity: OrganizationEntity) -> OrganizationEntity:
        model = OrganizationMapper.to_model(organization_entity)
        model.save()
        return OrganizationMapper.to_entity(model)

    def get_list(self, limit: int, offset: int) -> EntityListPage[OrganizationEntity]:
        models = OrganizationModel.objects.order_by("name", "pk")
        return EntityListPage(
            items=tuple(OrganizationMapper.to_entity(model) for model in models[offset : offset + limit]),
            total=models.count(),
        )

    def set_active(self, organization_id: int, is_active: bool) -> OrganizationEntity | None:
        model = OrganizationModel.objects.filter(pk=organization_id).first()
        if model is None:
            return None
        model.is_active = is_active
        model.save(update_fields=["is_active", "modified_at"])
        return OrganizationMapper.to_entity(model)

    # def delete_by_id(self, obj_id: int) -> bool:
    #     deleted_count, _ = OrganizationModel.objects.filter(id=obj_id).delete()
    #     return deleted_count > 0
