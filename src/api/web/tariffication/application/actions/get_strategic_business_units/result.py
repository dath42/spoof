from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Self

from src.shared_kernel.application.result import Result


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.strategic_business_units import (
        StrategicBusinessUnitForListRepoDTO,
        StrategicBusinessUnitsRepoOutput,
    )


@dataclass(frozen=True)
class StrategicBusinessUnitResultDTO:
    id: int
    name: str
    code: str

    @classmethod
    def from_repo_dto(cls: type[Self], dto: StrategicBusinessUnitForListRepoDTO) -> Self:
        return cls(
            id=dto.id,
            name=dto.name,
            code=dto.code,
        )


@dataclass(frozen=True)
class GetStrategicBusinessUnitsResult(Result):
    strategic_business_units: tuple[StrategicBusinessUnitResultDTO, ...]
    total_count: int

    @classmethod
    def from_repo_dto(cls: type[Self], dto: StrategicBusinessUnitsRepoOutput) -> Self:
        return cls(
            strategic_business_units=tuple(
                StrategicBusinessUnitResultDTO.from_repo_dto(strategic_business_unit)
                for strategic_business_unit in dto.strategic_business_units
            ),
            total_count=dto.total_count,
        )
