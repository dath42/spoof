from __future__ import annotations

from dataclasses import dataclass
from typing import Self

from src.api.web.tariffication.application.repo_dto.sales_regions import GetSalesRegionsRepoOutput
from src.shared_kernel.application.result import Result


@dataclass(frozen=True)
class SalesRegionResultDTO:
    id: int
    name: str
    sales_region_parent: int


@dataclass(frozen=True)
class GetSalesRegionsResult(Result):
    sales_regions: tuple[SalesRegionResultDTO, ...]
    total_count: int

    @classmethod
    def from_repo_dto(cls: type[Self], dto: GetSalesRegionsRepoOutput) -> Self:
        return cls(
            sales_regions=tuple(
                SalesRegionResultDTO(
                    id=item.id,
                    name=item.name,
                    sales_region_parent=item.sales_region_parent,
                )
                for item in dto.sales_regions
            ),
            total_count=dto.total_count,
        )
