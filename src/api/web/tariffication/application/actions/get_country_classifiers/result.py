from dataclasses import dataclass

from src.shared_kernel.application.result import Result


@dataclass(frozen=True)
class CountryClassifierResultDTO:
    id: int
    name: str


@dataclass(frozen=True)
class GetCountryClassifiersResult(Result):
    country_classifiers: tuple[CountryClassifierResultDTO, ...]
    total_count: int
