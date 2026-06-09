from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import uuid4

import pytest

from src.api.web.tariffication.application.actions.get_product_groups.sorting_enum import ProductGroupsSortingEnum
from src.api.web.tariffication.application.repo_dto.product_groups import GetProductGroupsRepoInput
from src.shared_kernel.application.pagination import PageSizePagination
from src.tariffication.adapters.db.models.reference_books import (
    Nomenclature,
    NomenclatureParent,
    ProductGroup,
    ProductGroupParent,
)


if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession


@pytest.fixture
def create_product_group_parent(db_session_in_active_transaction: AsyncSession):
    async def _factory(
        name: str = 'Папка группы продуктов',
        nested_depth: int = 1,
        parent: ProductGroupParent | None = None,
        is_archived: bool = False,
    ) -> ProductGroupParent:
        product_group_parent = ProductGroupParent(
            name=name,
            nested_depth=nested_depth,
            parent=parent,
            guid=uuid4(),
            is_archived=is_archived,
        )
        db_session_in_active_transaction.add(product_group_parent)
        await db_session_in_active_transaction.flush()
        return product_group_parent

    return _factory


@pytest.fixture
def create_nomenclature_parent(db_session_in_active_transaction: AsyncSession):
    async def _factory(
        name: str = 'Папка номенклатуры',
        nested_depth: int = 1,
        parent_id: int | None = None,
        is_archived: bool = False,
    ) -> NomenclatureParent:
        nomenclature_parent = NomenclatureParent(
            name=name,
            nested_depth=nested_depth,
            parent_id=parent_id,
            guid=uuid4(),
            is_archived=is_archived,
        )
        db_session_in_active_transaction.add(nomenclature_parent)
        await db_session_in_active_transaction.flush()
        return nomenclature_parent

    return _factory


@pytest.fixture
def create_nomenclature(
    db_session_in_active_transaction: AsyncSession,
    create_nomenclature_parent,
):
    async def _factory(
        name: str = 'Тестовая номенклатура',
        ekn: str = '12345',
        parent: NomenclatureParent | None = None,
        is_archived: bool = False,
    ) -> Nomenclature:
        nomenclature = Nomenclature(
            name=name,
            ekn=ekn,
            parent_id=parent.id if parent else (await create_nomenclature_parent()).id,
            guid=uuid4(),
            is_archived=is_archived,
        )
        db_session_in_active_transaction.add(nomenclature)
        await db_session_in_active_transaction.flush()
        return nomenclature

    return _factory


@pytest.fixture
def create_product_group(db_session_in_active_transaction: AsyncSession):
    async def _factory(
        name: str = 'Тестовая группа продуктов',
        parent: ProductGroupParent | None = None,
        nomenclatures: list[Nomenclature] | None = None,
        is_all_products_required: bool = True,
        is_archived: bool = False,
        is_external: bool = False,
    ) -> ProductGroup:
        product_group = ProductGroup(
            name=name,
            parent=parent,
            nomenclatures=nomenclatures or [],
            guid=uuid4(),
            is_all_products_required=is_all_products_required,
            is_archived=is_archived,
            is_external=is_external,
        )
        db_session_in_active_transaction.add(product_group)
        await db_session_in_active_transaction.flush()
        return product_group

    return _factory


@pytest.fixture
def get_product_groups_repo_input():
    def _factory(
        parent_id: int | None = None,
        search_str: str | None = None,
        is_archived: bool | None = None,
        page: int = 1,
        size: int = 100,
        sort_fields: tuple[ProductGroupsSortingEnum] | None = None,
    ) -> GetProductGroupsRepoInput:
        return GetProductGroupsRepoInput(
            parent_id=parent_id,
            search_str=search_str,
            is_archived=is_archived,
            pagination=PageSizePagination(page=page, size=size),
            sort_fields=sort_fields,
        )

    return _factory
