from dataclasses import dataclass

from src.shared_kernel.application.result import Result


@dataclass(frozen=True)
class UomClassifierResultDTO:
    id: int
    name: str
    short_name: str


@dataclass(frozen=True)
class GetUomClassifiersResult(Result):
    uom_classifiers: tuple[UomClassifierResultDTO, ...]
    total_count: int
