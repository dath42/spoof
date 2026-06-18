from dataclasses import dataclass

from src.shared_kernel.application.result import Result


@dataclass(frozen=True)
class BusinessUnitResultDTO:
    id: int
    name: str


@dataclass(frozen=True)
class LineOfActivityResultDTO:
    id: int
    name: str
    business_unit: BusinessUnitResultDTO | None


@dataclass(frozen=True)
class GetLinesOfActivityResult(Result):
    lines_of_activity: tuple[LineOfActivityResultDTO, ...]
    total_count: int
