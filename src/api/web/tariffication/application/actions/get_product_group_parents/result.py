from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Self

from src.shared_kernel.application.result import Result


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.product_groups import (
        ProductGroupParentDTO,
        ProductGroupParentsRepoOutput,
    )


@dataclass(frozen=True)
class ProductGroupParentResultDTO:
    id: int
    name: str
    children: tuple[ProductGroupParentResultDTO, ...]

    @classmethod
    def from_repo_dto(cls: type[Self], dto: ProductGroupParentDTO) -> Self:
        return cls(
            id=dto.id,
            name=dto.name,
            children=tuple(cls.from_repo_dto(child) for child in dto.children),
        )


@dataclass(frozen=True)
class GetProductGroupParentsResult(Result):
    parents: tuple[ProductGroupParentResultDTO, ...]

    @classmethod
    def from_repo_dto(cls: type[Self], dto: ProductGroupParentsRepoOutput) -> Self:
        return cls(parents=tuple(ProductGroupParentResultDTO.from_repo_dto(parent) for parent in dto.parents))
