from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Self

from src.shared_kernel.application.result import Result


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.regions import RegionParentRepoDTO, RegionParentsRepoOutput


@dataclass(frozen=True)
class RegionResultDTO:
    id: int
    name: str
    regions: tuple[RegionResultDTO, ...]
    is_allowed_for_query: bool

    @classmethod
    def from_repo_dto(cls: type[Self], dto: RegionParentRepoDTO) -> Self:
        return cls(
            id=dto.id,
            name=dto.name,
            regions=tuple(cls.from_repo_dto(region) for region in dto.regions),
            is_allowed_for_query=dto.is_allowed_for_query,
        )


@dataclass(frozen=True)
class GetRegionParentsResult(Result):
    regions: tuple[RegionResultDTO, ...]

    @classmethod
    def from_repo_dto(cls: type[Self], dto: RegionParentsRepoOutput) -> Self:
        return cls(regions=tuple(RegionResultDTO.from_repo_dto(region) for region in dto.regions))
