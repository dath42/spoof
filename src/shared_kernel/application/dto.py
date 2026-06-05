import datetime as dt
from dataclasses import dataclass


@dataclass(frozen=True)
class PaginationResultDTO:
    id_list: list[int]
    total_count: int


@dataclass(frozen=True)
class PeriodDTO:
    start_at: dt.datetime
    end_at: dt.datetime | None
