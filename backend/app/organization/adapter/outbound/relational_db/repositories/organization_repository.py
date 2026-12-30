from django.db import DatabaseError, IntegrityError, transaction

from app.organization.adapter.outbound.relational_db.mappers.organization_mapper import (
    OrganizationMapper,
)
from app.organization.adapter.outbound.relational_db.models.organization import (
    TAX_ID_UNIQUE_CONSTRAINT,
)
from app.organization.adapter.outbound.relational_db.models.organization import (
    Organization as OrganizationModel,
)
from app.organization.core.domain.entities.organization import (
    Organization as OrganizationEntity,
)
from app.organization.core.domain.exceptions import (
    OrganizationNotFoundError,
    TaxIdDuplicationError,
)
from app.organization.core.ports.spi.db.repositories.organization_port import (
    OrganizationPort,
)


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
        _save_with_unique_tax_id(model, force_insert=True)
        return OrganizationMapper.to_entity(model)

    def update_obj(
        self, organization_entity: OrganizationEntity, fields: frozenset[str]
    ) -> OrganizationEntity:
        model = OrganizationMapper.to_model(organization_entity)
        # Only the changed columns, so a parallel edit of the other ones is not undone.
        _save_with_unique_tax_id(model, update_fields=[*fields, "modified_at"])
        return OrganizationMapper.to_entity(OrganizationModel.objects.get(pk=model.pk))

    # def delete_by_id(self, obj_id: int) -> bool:
    #     deleted_count, _ = OrganizationModel.objects.filter(id=obj_id).delete()
    #     return deleted_count > 0


# The check in the use case can lose a race with another request; the database constraint is the last guard.
def _save_with_unique_tax_id(
    model: OrganizationModel, force_insert: bool = False, update_fields: list[str] | None = None
) -> None:
    try:
        with transaction.atomic():
            model.save(force_insert=force_insert, update_fields=update_fields)
    except IntegrityError as error:
        if TAX_ID_UNIQUE_CONSTRAINT in str(error) and model.tax_id is not None:
            raise TaxIdDuplicationError(model.tax_id) from error
        raise
    except DatabaseError as error:
        if update_fields is not None and not OrganizationModel.objects.filter(pk=model.pk).exists():
            raise OrganizationNotFoundError(model.pk) from error
        raise
