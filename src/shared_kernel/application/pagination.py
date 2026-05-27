from dataclasses import dataclass


@dataclass(frozen=True)
class PageSizePagination:
    page: int
    size: int
