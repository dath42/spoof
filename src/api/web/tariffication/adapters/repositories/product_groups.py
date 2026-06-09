from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, ClassVar

from sqlalchemy import Row, and_, func, select
from sqlalchemy.exc import NoResultFound
from sqlalchemy.orm import InstrumentedAttribute, joinedload, load_only, selectinload

from src.api.web.tariffication.application.actions.get_product_groups.sorting_enum import ProductGroupsSortingEnum
from src.api.web.tariffication.application.repo_dto.product_groups import (
    ProductGroupForListRepoDTO,
    ProductGroupNomenclatureRepoDTO,
    ProductGroupParentDTO,
    ProductGroupParentRepoDTO,
    ProductGroupParentsRepoOutput,
    ProductGroupRepoOutput,
    ProductGroupsRepoOutput,
)
from src.api.web.tariffication.application.repositories.product_groups import ProductGroupsForReadAbstractRepo
from src.shared_kernel.adapters.paginator import alchemy_paginator
from src.shared_kernel.adapters.repo import AlchemyBaseRepo
from src.shared_kernel.adapters.sorter import alchemy_sorter
from src.shared_kernel.application.exceptions import NestingDepthError
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.domain.exceptions import NotFoundException
from src.tariffication.adapters.db.models.reference_books import Nomenclature, ProductGroup, ProductGroupParent


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.product_groups import (
        GetProductGroupParentsRepoInput,
        GetProductGroupRepoInput,
        GetProductGroupsRepoInput,
    )


class ProductGroupsForReadAlchemyRepo(ProductGroupsForReadAbstractRepo, AlchemyBaseRepo):
    _PRODUCT_GROUPS_SORTING_MAP: ClassVar[dict[ProductGroupsSortingEnum, InstrumentedAttribute]] = {
        ProductGroupsSortingEnum.CODE: ProductGroup.id,
        ProductGroupsSortingEnum.NAME: ProductGroup.name,
    }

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

    async def get_product_groups(self, dto: GetProductGroupsRepoInput) -> ProductGroupsRepoOutput:
        search_filters = [ProductGroup.parent_id == dto.parent_id]
        if dto.is_archived is not None:
            search_filters.append(ProductGroup.is_archived.is_(dto.is_archived))
        if dto.search_str:
            search_filters.append(ProductGroup.name.icontains(dto.search_str.strip(), autoescape=True))

        base_stmt = select(ProductGroup.id, ProductGroup.name, ProductGroup.is_archived).where(
            and_(True, *search_filters),
        )

        sorting_expressions = alchemy_sorter(dto.sort_fields, self._PRODUCT_GROUPS_SORTING_MAP)
        sorted_stmt = base_stmt.order_by(*sorting_expressions, ProductGroup.created_at.desc())
        paginated_stmt = alchemy_paginator(stmt=sorted_stmt, pagination=dto.pagination)

        async with self.session_manager.use_session() as session:
            total_count = await session.scalar(select(func.count()).select_from(base_stmt.subquery()))
            result_rows = (await session.execute(paginated_stmt)).all()

        return ProductGroupsRepoOutput(
            product_groups=tuple(
                ProductGroupForListRepoDTO(id=row.id, name=row.name, is_archived=row.is_archived) for row in result_rows
            ),
            total_count=total_count,
        )

    async def get_product_group_parents(self, dto: GetProductGroupParentsRepoInput) -> ProductGroupParentsRepoOutput:
        stmt = select(
            ProductGroupParent.id,
            ProductGroupParent.name,
            ProductGroupParent.parent_id,
        ).order_by(ProductGroupParent.id)

        async with self.session_manager.use_session() as session:
            result_rows = (await session.execute(stmt)).all()

        children_ids_by_parent: dict[int | None, list[int]] = defaultdict(list)
        row_by_id: dict[int, Row] = {}
        for row in result_rows:
            row_by_id[row.id] = row
            children_ids_by_parent[row.parent_id].append(row.id)

        return ProductGroupParentsRepoOutput(
            parents=tuple(
                self._fill_product_group_parents_nested_structure(
                    parent_id=root_parent_id,
                    row_by_id=row_by_id,
                    children_ids_by_parent=children_ids_by_parent,
                    max_nesting_depth=dto.max_nesting_depth,
                )
                for root_parent_id in children_ids_by_parent[None]
            ),
        )

    def _fill_product_group_parents_nested_structure(
        self,
        parent_id: int,
        row_by_id: dict[int, Row],
        children_ids_by_parent: dict[int | None, list[int]],
        max_nesting_depth: int,
        depth: int = 0,
    ) -> ProductGroupParentDTO:
        """Рекурсивно заполняет структуру вложенных папок групп товаров."""
        if depth > max_nesting_depth:
            raise NestingDepthError(f'Превышена максимальная глубина вложенности папок групп товаров: {parent_id=}')

        row = row_by_id[parent_id]
        return ProductGroupParentDTO(
            id=row.id,
            name=row.name,
            children=tuple(
                self._fill_product_group_parents_nested_structure(
                    parent_id=child_id,
                    row_by_id=row_by_id,
                    children_ids_by_parent=children_ids_by_parent,
                    max_nesting_depth=max_nesting_depth,
                    depth=depth + 1,
                )
                for child_id in children_ids_by_parent[parent_id]
            ),
        )


class ProductGroupsForReadInMemoryRepo(ProductGroupsForReadAbstractRepo):
    """In-memory реализация ProductGroupsForReadAbstractRepo для unit-тестов."""

    _DTO_SORT_ATTR: ClassVar[dict[ProductGroupsSortingEnum, str]] = {
        ProductGroupsSortingEnum.CODE: 'id',
        ProductGroupsSortingEnum.NAME: 'name',
    }

    def __init__(self) -> None:
        super().__init__()
        self.product_group_repo_output_dto: ProductGroupRepoOutput | None = None
        self.product_groups: dict[int, dict] = {}
        self.product_group_parents_dto: ProductGroupParentsRepoOutput = ProductGroupParentsRepoOutput(parents=tuple())

    async def get_product_group_by_id(self, dto: GetProductGroupRepoInput) -> ProductGroupRepoOutput:
        if not self.product_group_repo_output_dto or self.product_group_repo_output_dto.id != dto.id:
            raise NotFoundException(f'Группа товаров id: {dto.id} не найдена.')

        return self.product_group_repo_output_dto

    async def get_product_groups(self, dto: GetProductGroupsRepoInput) -> ProductGroupsRepoOutput:
        search_value = dto.search_str.strip().lower() if dto.search_str else None
        filtered = [
            product_group
            for product_group in self.product_groups.values()
            if (product_group['parent_id'] == dto.parent_id)
            and (dto.is_archived is None or product_group['is_archived'] is dto.is_archived)
            and (not search_value or search_value in str(product_group['name']).lower())
        ]
        sorted_product_groups = ProductGroupsForReadInMemoryRepo._sort_product_groups(filtered, dto.sort_fields)
        total_count = len(sorted_product_groups)
        paginated = self._paginate_product_groups(sorted_product_groups, dto.pagination)
        return ProductGroupsRepoOutput(
            product_groups=tuple(
                ProductGroupForListRepoDTO(
                    id=int(product_group['id']),
                    name=str(product_group['name']),
                    is_archived=bool(product_group['is_archived']),
                )
                for product_group in paginated
            ),
            total_count=total_count,
        )

    async def get_product_group_parents(self, dto: GetProductGroupParentsRepoInput) -> ProductGroupParentsRepoOutput:
        return self.product_group_parents_dto

    @classmethod
    def _sort_product_groups(
        cls,
        product_groups: list[dict],
        sort_fields: list[ProductGroupsSortingEnum] | None,
    ) -> list[dict]:
        if not sort_fields:
            return sorted(product_groups, key=lambda item: item['id'])

        sorted_product_groups = list(product_groups)
        for sort_field in reversed(sort_fields):
            original = type(sort_field)(sort_field.original_value)
            attr_name = cls._DTO_SORT_ATTR[original]
            reverse = sort_field.is_descending or False
            sorted_product_groups.sort(key=lambda item, name=attr_name: item[name], reverse=reverse)
        return sorted_product_groups

    @staticmethod
    def _paginate_product_groups(product_groups: list[dict], pagination: PageSizePagination) -> list[dict]:
        start = pagination.size * (pagination.page - 1)
        return product_groups[start : start + pagination.size]
