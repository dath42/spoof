from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Self

from src.shared_kernel.application.result import Result


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.product_groups import ProductGroupsRepoOutput


@dataclass(frozen=True)
class ProductGroupResultDTO:
    id: int
    name: str
    is_archived: bool


@dataclass(frozen=True)
class GetProductGroupsResult(Result):
    product_groups: tuple[ProductGroupResultDTO, ...]
    total_count: int

    @classmethod
    def from_repo_dto(cls: type[Self], dto: ProductGroupsRepoOutput) -> Self:
        return cls(
            product_groups=tuple(
                ProductGroupResultDTO(
                    id=product_group.id,
                    name=product_group.name,
                    is_archived=product_group.is_archived,
                )
                for product_group in dto.product_groups
            ),
            total_count=dto.total_count,
        )
