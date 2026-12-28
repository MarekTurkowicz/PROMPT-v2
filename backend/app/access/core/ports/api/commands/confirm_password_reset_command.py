from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class ConfirmPasswordResetCommand:
    uid: str
    token: str = field(repr=False)
    new_password: str = field(repr=False)
