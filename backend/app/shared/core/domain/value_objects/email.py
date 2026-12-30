import re
from dataclasses import dataclass
from typing import ClassVar

from app.shared.core.domain.constants import EMAIL_LOWERCASE, EMAIL_MAX_LENGTH
from app.shared.core.domain.exceptions import InvalidEmailError

_ATOM = r"[a-z0-9!#$%&'*+/=?^_`{|}~-]+"
# [^\W_] is any letter or digit, so internationalized domain names pass
_LABEL = r"[^\W_](?:(?:[^\W_]|-){0,61}[^\W_])?"
_TOP_LEVEL = r"(?:xn--[a-z0-9]{1,59}|[^\W\d_](?:(?:[^\W\d_]|-){0,61}[^\W\d_]))"
_FORMAT = re.compile(rf"{_ATOM}(?:\.{_ATOM})*@(?:{_LABEL}\.)+{_TOP_LEVEL}")


@dataclass(frozen=True, slots=True)
class Email:
    LOWERCASE: ClassVar[bool] = EMAIL_LOWERCASE
    MAX_LENGTH: ClassVar[int] = EMAIL_MAX_LENGTH

    value: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "value", self.normalize(self.value))
        if len(self.value) > self.MAX_LENGTH:
            raise InvalidEmailError(self.value, f"must be at most {self.MAX_LENGTH} characters")
        if not _FORMAT.fullmatch(self.value):
            raise InvalidEmailError(self.value, "must be an email address")

    @staticmethod
    def normalize(value: str) -> str:
        return value.strip().lower()
