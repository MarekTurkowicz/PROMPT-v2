from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_permission
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.finance.core.domain.delete_fundings_result import DeleteFundingsResult, SkippedFunding
from app.finance.core.domain.enums.funding_skip_reason import FundingSkipReason
from app.finance.core.ports.api.commands.delete_fundings_command import DeleteFundingsCommand
from app.finance.core.ports.api.delete_fundings_port import DeleteFundingsPort
from app.finance.core.ports.spi.db.repositories.funding_port import FundingPort
from app.shared.core.ports.api.actor import Actor


class DeleteFundingsUseCase(DeleteFundingsPort):
    def __init__(self, funding_repository: FundingPort, authorizer: Authorizer) -> None:
        self._funding_repository = funding_repository
        self._authorizer = authorizer

    @requires_permission(PermissionEnum.DELETE_FUNDINGS)
    def execute(self, actor: Actor, command: DeleteFundingsCommand) -> DeleteFundingsResult:
        requested = tuple(dict.fromkeys(command.funding_ids))
        own_ids = {
            funding.id
            for funding in self._funding_repository.get_by_ids(requested)
            if funding.id is not None and funding.organization_id == command.organization_id
        }
        attached_ids = self._funding_repository.get_attached_funding_ids(tuple(own_ids))

        deleted: list[int] = []
        skipped: list[SkippedFunding] = []
        for funding_id in requested:
            # Another organization's funding is reported as not found, so its existence is not revealed.
            if funding_id not in own_ids:
                skipped.append(SkippedFunding(funding_id, FundingSkipReason.FUNDING_NOT_FOUND))
            elif funding_id in attached_ids:
                skipped.append(SkippedFunding(funding_id, FundingSkipReason.FUNDING_IN_USE))
            else:
                deleted.append(funding_id)

        if deleted:
            self._funding_repository.delete_many(tuple(deleted))
        return DeleteFundingsResult(deleted_funding_ids=tuple(deleted), skipped=tuple(skipped))
