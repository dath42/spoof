from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Self

from src.shared_kernel.application.result import Result


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.cartographic_polygons import (
        CartographicPolygonParentDTO,
        CartographicPolygonParentsRepoOutput,
    )


@dataclass(frozen=True)
class CartographicPolygonParentResultDTO:
    id: int
    name: str
    children: tuple[CartographicPolygonParentResultDTO, ...]

    @classmethod
    def from_repo_dto(cls: type[Self], dto: CartographicPolygonParentDTO) -> Self:
        return cls(
            id=dto.id,
            name=dto.name,
            children=tuple(cls.from_repo_dto(child) for child in dto.children),
        )


@dataclass(frozen=True)
class GetCartographicPolygonParentsResult(Result):
    parents: tuple[CartographicPolygonParentResultDTO, ...]

    @classmethod
    def from_repo_dto(cls: type[Self], dto: CartographicPolygonParentsRepoOutput) -> Self:
        return cls(parents=tuple(CartographicPolygonParentResultDTO.from_repo_dto(parent) for parent in dto.parents))
