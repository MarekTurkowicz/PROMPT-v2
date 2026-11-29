from enum import StrEnum


def enum_choices(enum: type[StrEnum]) -> list[tuple[str, str]]:
    """Pairs for a Django choices argument. The stored value is the displayed name."""
    return [(member.value, member.value) for member in enum]


def enum_values(enum: type[StrEnum]) -> list[str]:
    return [member.value for member in enum]
