import logging
from urllib.parse import urlencode

from django.conf import settings
from django.core.mail import send_mail

from app.access.core.domain.entities.password_reset_token import PasswordResetToken
from app.access.core.ports.spi.mail.password_reset_mail_port import (
    PasswordResetMailPort,
)

logger = logging.getLogger(__name__)


class DjangoPasswordResetMail(PasswordResetMailPort):
    def is_enabled(self) -> bool:
        return bool(settings.EMAIL_ENABLED)

    def send_reset_link(self, reset_token: PasswordResetToken) -> None:
        query = urlencode({"uid": reset_token.uid, "token": reset_token.token})
        link = f"{settings.FRONTEND_URL}/reset-password?{query}"
        try:
            send_mail(
                "PROMT password reset",
                f"Set a new password for your PROMT account:\n\n{link}\n\n"
                "If you did not ask for this, ignore this message.",
                settings.DEFAULT_FROM_EMAIL,
                [reset_token.email],
            )
        except Exception:
            # An error response would appear only for existing accounts and reveal them.
            logger.exception("Sending the password reset e-mail failed.")
