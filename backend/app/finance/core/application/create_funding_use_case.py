from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.finance.core.domain.constants import DEFAULT_CURRENCY
from app.finance.core.domain.entities.funding import Funding
from app.finance.core.ports.api.commands.create_funding_command import CreateFundingCommand
from app.finance.core.ports.api.create_funding_port import CreateFundingPort
from app.finance.core.ports.spi.db.repositories.funding_port import FundingPort
from app.organization.core.domain.exceptions import OrganizationNotFoundError
from app.organization.core.ports.spi.db.repositories.organization_port import (
    OrganizationPort,
)
from app.shared.core.ports.api.actor import Actor


class CreateFundingUseCase(CreateFundingPort):
    def __init__(
        self,
        organization_repository: OrganizationPort,
        funding_repository: FundingPort,
        authorizer: Authorizer,
    ) -> None:
        self._organization_repository = organization_repository
        self._funding_repository = funding_repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.CREATE_FUNDING)
    def execute(self, actor: Actor, command: CreateFundingCommand) -> Funding:
        organization = self._organization_repository.get_by_id(command.organization_id)
        if organization is None:
            raise OrganizationNotFoundError(command.organization_id)

        currency = command.currency
        if currency is None:
            currency = organization.settings.currency or DEFAULT_CURRENCY

        funding = Funding(
            id=None,
            organization_id=command.organization_id,
            type=command.type,
            name=command.name,
            amount_total=command.amount_total,
            currency=currency,
            funder=command.funder,
            program=command.program,
            agreement_number=command.agreement_number,
            start_date=command.start_date,
            end_date=command.end_date,
            reporting_deadline=command.reporting_deadline,
            description=command.description,
        )
        return self._funding_repository.create_obj(funding)
