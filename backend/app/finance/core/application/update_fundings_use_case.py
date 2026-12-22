from dataclasses import fields, replace
from decimal import Decimal

from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.finance.core.domain.entities.funding import Funding
from app.finance.core.domain.enums.funding_skip_reason import FundingSkipReason
from app.finance.core.domain.enums.funding_type import FundingType
from app.finance.core.domain.exceptions import InvalidFundingDatesError
from app.finance.core.domain.funding_bulk_results import SkippedFunding, UpdateFundingsResult
from app.finance.core.ports.api.commands.update_fundings_command import UpdateFundingsCommand
from app.finance.core.ports.api.update_fundings_port import UpdateFundingsPort
from app.finance.core.ports.spi.db.repositories.funding_port import FundingPort
from app.shared.core.ports.api.actor import Actor
from app.shared.core.ports.api.unset import UNSET

_KEY_FIELDS = {"organization_id", "funding_ids"}


class UpdateFundingsUseCase(UpdateFundingsPort):
    def __init__(self, funding_repository: FundingPort, authorizer: Authorizer) -> None:
        self._funding_repository = funding_repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.UPDATE_FUNDINGS)
    def execute(self, actor: Actor, command: UpdateFundingsCommand) -> UpdateFundingsResult:
        changes = {
            field.name: getattr(command, field.name)
            for field in fields(command)
            if field.name not in _KEY_FIELDS and getattr(command, field.name) is not UNSET
        }
        _check_values_shared_by_all(changes)
        requested = tuple(dict.fromkeys(command.funding_ids))
        own = {
            funding.id: funding
            for funding in self._funding_repository.get_by_ids(requested)
            if funding.id is not None and funding.organization_id == command.organization_id
        }

        updated: list[Funding] = []
        skipped: list[SkippedFunding] = []
        for funding_id in requested:
            funding = own.get(funding_id)
            if funding is None:
                skipped.append(SkippedFunding(funding_id, FundingSkipReason.FUNDING_NOT_FOUND))
                continue
            # Only the dates depend on each funding's own values; any other invalid value is
            # the same for all of them, so it rejects the whole request.
            try:
                updated.append(replace(funding, **changes))
            except InvalidFundingDatesError:
                skipped.append(SkippedFunding(funding_id, FundingSkipReason.INVALID_FUNDING_DATES))

        if updated:
            self._funding_repository.update_many(tuple(updated), tuple(changes))
        return UpdateFundingsResult(
            updated_funding_ids=tuple(funding.id for funding in updated if funding.id is not None),
            skipped=tuple(skipped),
        )


def _check_values_shared_by_all(changes: dict[str, object]) -> None:
    """Runs the entity rules on the sent values alone, so a value that is invalid for every funding
    rejects the request even when none of the ids is found; only dates can clash per funding."""
    probe: dict[str, object] = {
        "id": None,
        "organization_id": None,
        "type": FundingType.INTERNAL,
        "name": "-",
        "amount_total": Decimal(1),
    }
    Funding(**(probe | changes))  # type: ignore[arg-type]
