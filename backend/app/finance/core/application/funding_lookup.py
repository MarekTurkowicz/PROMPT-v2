from app.finance.core.domain.entities.funding import Funding
from app.finance.core.domain.exceptions import FundingNotFoundError
from app.finance.core.ports.spi.db.repositories.funding_port import FundingPort


def get_organization_funding(repository: FundingPort, organization_id: int, funding_id: int) -> Funding:
    funding = repository.get_by_id(funding_id)
    # A funding of another organization answers 404 too, so its existence is not revealed.
    if funding is None or funding.organization_id != organization_id:
        raise FundingNotFoundError(funding_id)
    return funding
