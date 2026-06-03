from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Self

from src.api.web.tariffication.application.repo_dto.regions import RegionsRepoOutput
from src.shared_kernel.application.result import Result


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.regions import RegionsRepoOutput


@dataclass(frozen=True)
class RegionResultDTO:
    id: int
    name: str


@dataclass(frozen=True)
class GetRegionsResult(Result):
    regions: tuple[RegionResultDTO, ...]
    total_count: int

    @classmethod
    def from_repo_dto(cls: type[Self], dto: RegionsRepoOutput) -> Self:
        return cls(
            regions=tuple(RegionResultDTO(id=region.id, name=region.name) for region in dto.regions),
            total_count=dto.total_count,
        )
