from app.access.core.application.authorizer import Authorizer
from app.access.core.application.requires_permission import requires_staff
from app.access.core.domain.entities.user import User
from app.access.core.domain.exceptions import UserNotFoundError
from app.access.core.ports.user_port import UserPort
from app.administration.core.domain.exceptions import (
    CannotBlockOwnAccountError,
    CannotChangeSuperuserError,
)
from app.administration.core.ports.api.commands.set_user_active_command import SetUserActiveCommand
from app.administration.core.ports.api.set_user_active_port import SetUserActivePort
from app.shared.core.ports.api.actor import Actor


class SetUserActiveUseCase(SetUserActivePort):
    def __init__(self, repository: UserPort, authorizer: Authorizer) -> None:
        self._repository = repository
        self._authorizer = authorizer

    @requires_staff
    def execute(self, actor: Actor, command: SetUserActiveCommand) -> User:
        if command.user_id == actor.user_id and not command.is_active:
            raise CannotBlockOwnAccountError(actor.user_id)
        target = self._repository.get_by_id(command.user_id)
        if target is None:
            raise UserNotFoundError(command.user_id)
        if target.is_superuser and not actor.is_superuser:
            raise CannotChangeSuperuserError(command.user_id)
        user = self._repository.set_active(command.user_id, command.is_active)
        if user is None:
            raise UserNotFoundError(command.user_id)
        return user
