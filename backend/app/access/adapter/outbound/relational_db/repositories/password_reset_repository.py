from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode

from app.access.adapter.outbound.relational_db.models.user import User
from app.access.core.domain.entities.password_reset_token import PasswordResetToken
from app.access.core.domain.exceptions import (
    InvalidPasswordResetTokenError,
    WeakPasswordError,
)
from app.access.core.ports.spi.db.repositories.password_reset_port import (
    PasswordResetPort,
)


class PasswordResetRepository(PasswordResetPort):
    def create_reset_token(self, email: str) -> PasswordResetToken | None:
        user = User.objects.filter(email=User.objects.normalize_email(email), is_active=True).first()
        if user is None:
            return None
        return PasswordResetToken(
            email=user.email,
            uid=urlsafe_base64_encode(force_bytes(user.pk)),
            token=default_token_generator.make_token(user),
        )

    def reset_password(self, uid: str, token: str, new_password: str) -> None:
        user = self._find_active_user(uid)
        if user is None or not default_token_generator.check_token(user, token):
            raise InvalidPasswordResetTokenError()
        try:
            validate_password(new_password, user=user)
        except ValidationError as error:
            raise WeakPasswordError(error.messages) from error
        # The token is signed over the password hash, so saving a new one makes it unusable.
        user.set_password(new_password)
        user.save(update_fields=["password"])

    def _find_active_user(self, uid: str) -> User | None:
        try:
            user_id = int(force_str(urlsafe_base64_decode(uid)))
        except ValueError:
            return None
        return User.objects.filter(pk=user_id, is_active=True).first()
