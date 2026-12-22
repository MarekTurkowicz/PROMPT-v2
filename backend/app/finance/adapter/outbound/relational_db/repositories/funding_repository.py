from django.db.models import ProtectedError

from app.finance.adapter.outbound.relational_db.mappers.funding_mapper import FundingMapper
from app.finance.adapter.outbound.relational_db.models.funding import Funding as FundingModel
from app.finance.core.domain.entities.funding import Funding as FundingEntity
from app.finance.core.domain.exceptions import FundingInUseError, FundingNotFoundError
from app.finance.core.ports.spi.db.repositories.funding_port import FundingPort
from app.shared.core.domain.entity_list_page import EntityListPage


class FundingRepository(FundingPort):
    def get_funding_page_for_organization(
        self,
        organization_id: int,
        limit: int,
        offset: int,
    ) -> EntityListPage[FundingEntity]:
        queryset = FundingModel.objects.filter(organization_id=organization_id).order_by("name", "id")
        total = queryset.count()
        items = tuple(FundingMapper.to_entity(funding) for funding in queryset[offset : offset + limit])
        return EntityListPage(items=items, total=total)

    def get_by_id(self, funding_id: int) -> FundingEntity | None:
        model = FundingModel.objects.filter(pk=funding_id).first()
        return None if model is None else FundingMapper.to_entity(model)

    def create_obj(self, funding_entity: FundingEntity) -> FundingEntity:
        model = FundingMapper.to_model(funding_entity)
        model.pk = None
        model.save(force_insert=True)
        return FundingMapper.to_entity(model)

    def update_obj(self, funding_entity: FundingEntity) -> FundingEntity:
        if funding_entity.id is None or not FundingModel.objects.filter(pk=funding_entity.id).exists():
            raise FundingNotFoundError(funding_entity.id or 0)
        model = FundingMapper.to_model(funding_entity)
        model.save(force_update=True)
        return FundingMapper.to_entity(model)

    def delete_obj(self, funding_id: int) -> None:
        # Detached project_funding rows stay as history and PROTECT the funding, so any attachment blocks it.
        try:
            deleted, _ = FundingModel.objects.filter(pk=funding_id).delete()
        except ProtectedError as error:
            raise FundingInUseError(funding_id) from error
        if deleted == 0:
            raise FundingNotFoundError(funding_id)
