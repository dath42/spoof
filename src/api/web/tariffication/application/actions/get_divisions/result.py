from dataclasses import dataclass

from src.shared_kernel.application.result import Result


@dataclass(frozen=True)
class DivisionResultDTO:
    id: int
    name: str
    oks: str | None
    sales_region: str | None


@dataclass(frozen=True)
class GetDivisionsResult(Result):
    divisions: tuple[DivisionResultDTO, ...]
    total_count: int
