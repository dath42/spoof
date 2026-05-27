from dataclasses import dataclass


@dataclass(frozen=True)
class PaginationResultDTO:
    id_list: list[int]
    total_count: int
