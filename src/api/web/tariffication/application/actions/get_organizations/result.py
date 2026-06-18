from dataclasses import dataclass

from src.shared_kernel.application.result import Result


@dataclass(frozen=True)
class ProductionDivisionResultDTO:
    id: int
    name: str


@dataclass(frozen=True)
class OrganizationResultDTO:
    id: int
    name: str
    full_name: str
    inn: str
    kpp: str | None
    production_division: ProductionDivisionResultDTO


@dataclass(frozen=True)
class GetOrganizationsResult(Result):
    organizations: tuple[OrganizationResultDTO, ...]
    total_count: int
