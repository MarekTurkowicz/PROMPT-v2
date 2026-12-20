from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class EntityListPage[T]:
    items: tuple[T, ...]
    total: int
