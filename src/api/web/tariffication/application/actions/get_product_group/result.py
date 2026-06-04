from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Self

from src.shared_kernel.application.result import Result


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.product_groups import ProductGroupRepoOutput


@dataclass(frozen=True)
class ProductGroupParentDTO:
    id: int
    name: str


@dataclass(frozen=True)
class ProductGroupNomenclatureDTO:
    id: int
    name: str


@dataclass(frozen=True)
class GetProductGroupResult(Result):
    id: int
    name: str
    code: str
    is_all_products_in_group_required: bool
    parent: ProductGroupParentDTO | None
    nomenclatures: tuple[ProductGroupNomenclatureDTO]
    is_archived: bool

    @classmethod
    def from_repo_dto(cls: type[Self], dto: ProductGroupRepoOutput) -> Self:
        return cls(
            id=dto.id,
            name=dto.name,
            code=dto.code,
            is_all_products_in_group_required=dto.is_all_products_in_group_required,
            is_archived=dto.is_archived,
            parent=ProductGroupParentDTO(id=dto.parent.id, name=dto.parent.name) if dto.parent else None,
            nomenclatures=tuple(
                ProductGroupNomenclatureDTO(
                    id=nomenclature.id,
                    name=nomenclature.name,
                )
                for nomenclature in dto.nomenclatures
            ),
        )
