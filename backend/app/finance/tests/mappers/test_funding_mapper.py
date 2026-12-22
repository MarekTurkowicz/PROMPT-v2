from collections.abc import Callable
from datetime import UTC, date, datetime
from decimal import Decimal

import pytest

from app.finance.adapter.outbound.relational_db.mappers.funding_mapper import FundingMapper
from app.finance.adapter.outbound.relational_db.models.funding import Funding as FundingModel
from app.finance.core.domain.entities.funding import Funding
from app.finance.core.domain.enums.funding_type import FundingType

CREATED_AT = datetime(2026, 1, 2, tzinfo=UTC)


@pytest.fixture
def funding_model() -> FundingModel:
    model = FundingModel(
        organization_id=4,
        type=FundingType.GRANT.value,
        name="  Culture grant  ",
        funder="Ministry of Culture",
        program="Culture 2026",
        agreement_number="MK/1/2026",
        amount_total=Decimal("30000.00"),
        currency="EUR",
        start_date=date(2026, 1, 1),
        end_date=date(2026, 12, 31),
        reporting_deadline=date(2027, 1, 31),
        description="Opis",
    )
    model.pk = 9
    model.created_at = CREATED_AT
    return model


def test_maps_model_to_entity(funding_model: FundingModel) -> None:
    entity = FundingMapper.to_entity(funding_model)

    assert entity == Funding(
        id=9,
        organization_id=4,
        type=FundingType.GRANT,
        name="Culture grant",
        amount_total=Decimal("30000.00"),
        currency="EUR",
        funder="Ministry of Culture",
        program="Culture 2026",
        agreement_number="MK/1/2026",
        start_date=date(2026, 1, 1),
        end_date=date(2026, 12, 31),
        reporting_deadline=date(2027, 1, 31),
        description="Opis",
        created_at=CREATED_AT,
    )
    assert isinstance(entity.type, FundingType)


def test_maps_model_without_organization(funding_model: FundingModel) -> None:
    funding_model.organization_id = None
    funding_model.type = FundingType.INTERNAL.value

    entity = FundingMapper.to_entity(funding_model)

    assert entity.organization_id is None
    assert entity.type is FundingType.INTERNAL


def test_maps_entity_to_model(make_funding: Callable[..., Funding]) -> None:
    entity = make_funding(
        id=9,
        type=FundingType.SPONSORSHIP,
        name="Sponsor",
        amount_total=Decimal("1500.50"),
        funder="Company",
        start_date=date(2026, 2, 1),
        created_at=CREATED_AT,
    )

    model = FundingMapper.to_model(entity)

    assert model.pk == 9
    assert model.organization_id == 4
    assert model.type == "sponsorship"
    assert model.name == "Sponsor"
    assert model.amount_total == Decimal("1500.50")
    assert model.currency == "PLN"
    assert model.funder == "Company"
    assert model.program == ""
    assert model.agreement_number == ""
    assert model.start_date == date(2026, 2, 1)
    assert model.end_date is None
    assert model.reporting_deadline is None
    assert model.description == ""
    assert model.created_at == CREATED_AT


def test_new_entity_gives_model_without_pk(make_funding: Callable[..., Funding]) -> None:
    assert FundingMapper.to_model(make_funding(id=None)).pk is None
