from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import select
from sqlalchemy.exc import NoResultFound
from sqlalchemy.orm import joinedload, load_only, selectinload

from src.api.web.tariffication.application.repo_dto.product_groups import (
    ProductGroupNomenclatureRepoDTO,
    ProductGroupParentRepoDTO,
    ProductGroupRepoOutput,
)
from src.api.web.tariffication.application.repositories.product_groups import ProductGroupsForReadAbstractRepo
from src.shared_kernel.adapters.repo import AlchemyBaseRepo
from src.shared_kernel.domain.exceptions import NotFoundException
from src.tariffication.adapters.db.models.reference_books import Nomenclature, ProductGroup, ProductGroupParent


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.product_groups import GetProductGroupRepoInput


class ProductGroupsForReadAlchemyRepo(ProductGroupsForReadAbstractRepo, AlchemyBaseRepo):
    async def get_product_group_by_id(self, dto: GetProductGroupRepoInput) -> ProductGroupRepoOutput:
        stmt = (
            select(ProductGroup)
            .where(ProductGroup.id == dto.id)
            .options(
                joinedload(ProductGroup.parent).load_only(ProductGroupParent.id, ProductGroupParent.name),
                selectinload(ProductGroup.nomenclatures).load_only(Nomenclature.id, Nomenclature.name),
                load_only(
                    ProductGroup.id,
                    ProductGroup.name,
                    ProductGroup.is_all_products_required,
                    ProductGroup.is_archived,
                ),
            )
        )
        async with self.session_manager.use_session() as session:
            try:
                repo_product_group: ProductGroup = (await session.execute(stmt)).scalar_one()
            except NoResultFound as exc:
                raise NotFoundException(f'Группа товаров id: {dto.id} не найдена.') from exc

        return ProductGroupRepoOutput(
            id=repo_product_group.id,
            name=repo_product_group.name,
            code=str(repo_product_group.id),  # до уточнения источника данных используем id
            is_all_products_in_group_required=repo_product_group.is_all_products_required,
            is_archived=repo_product_group.is_archived,
            parent=ProductGroupParentRepoDTO(id=repo_product_group.parent.id, name=repo_product_group.parent.name)
            if repo_product_group.parent
            else None,
            nomenclatures=tuple(
                ProductGroupNomenclatureRepoDTO(
                    id=nomenclature.id,
                    name=nomenclature.name,
                )
                for nomenclature in repo_product_group.nomenclatures
            ),
        )


class ProductGroupsForReadInMemoryRepo(ProductGroupsForReadAbstractRepo):
    """In-memory реализация ProductGroupsForReadAbstractRepo для unit-тестов."""

    def __init__(self) -> None:
        super().__init__()
        self.product_group_repo_output_dto: ProductGroupRepoOutput | None = None

    async def get_product_group_by_id(self, dto: GetProductGroupRepoInput) -> ProductGroupRepoOutput:
        if not self.product_group_repo_output_dto or self.product_group_repo_output_dto.id != dto.id:
            raise NotFoundException(f'Группа товаров id: {dto.id} не найдена.')

        return self.product_group_repo_output_dto
