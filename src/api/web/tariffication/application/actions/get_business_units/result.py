from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Self

from src.shared_kernel.application.result import Result


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.business_units import (
        BusinessUnitForListRepoDTO,
        BusinessUnitsRepoOutput,
    )


@dataclass(frozen=True)
class BusinessUnitResultDTO:
    id: int
    name: str

    @classmethod
    def from_repo_dto(cls: type[Self], dto: BusinessUnitForListRepoDTO) -> Self:
        return cls(
            id=dto.id,
            name=dto.name,
        )


@dataclass(frozen=True)
class GetBusinessUnitsResult(Result):
    business_units: tuple[BusinessUnitResultDTO, ...]
    total_count: int

    @classmethod
    def from_repo_dto(cls: type[Self], dto: BusinessUnitsRepoOutput) -> Self:
        return cls(
            business_units=tuple(
                BusinessUnitResultDTO.from_repo_dto(business_unit) for business_unit in dto.business_units
            ),
            total_count=dto.total_count,
        )
