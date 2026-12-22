from app.finance.adapter.outbound.relational_db.models.funding import Funding as FundingModel
from app.finance.core.domain.entities.funding import Funding as FundingEntity
from app.finance.core.domain.enums.funding_type import FundingType
from app.shared.core.ports.spi.db.base_mapper import BaseMapper


class FundingMapper(BaseMapper[FundingModel, FundingEntity]):
    @staticmethod
    def to_entity(model: FundingModel) -> FundingEntity:
        return FundingEntity(
            id=model.pk,
            organization_id=model.organization_id,
            type=FundingType(model.type),
            name=model.name,
            amount_total=model.amount_total,
            currency=model.currency,
            funder=model.funder,
            program=model.program,
            agreement_number=model.agreement_number,
            start_date=model.start_date,
            end_date=model.end_date,
            reporting_deadline=model.reporting_deadline,
            description=model.description,
            created_at=model.created_at,
        )

    @staticmethod
    def to_model(entity: FundingEntity) -> FundingModel:
        model = FundingModel(
            organization_id=entity.organization_id,
            type=entity.type.value,
            name=entity.name,
            amount_total=entity.amount_total,
            currency=entity.currency,
            funder=entity.funder,
            program=entity.program,
            agreement_number=entity.agreement_number,
            start_date=entity.start_date,
            end_date=entity.end_date,
            reporting_deadline=entity.reporting_deadline,
            description=entity.description,
        )
        if entity.id is not None:
            model.pk = entity.id
        if entity.created_at is not None:
            model.created_at = entity.created_at
        return model
