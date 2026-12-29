from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class PasswordResetToken:
    email: str
    uid: str
    token: str
