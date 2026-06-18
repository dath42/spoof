from collections.abc import Awaitable, Callable
from uuid import uuid4

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.tariffication.adapters.db.models.reference_books import Nomenclature, ProductGroup, ProductGroupParent


@pytest.fixture
def product_groups_insert_nomenclature(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[[str], Awaitable[Nomenclature]]:
    async def _insert(name: str, ekn: str) -> Nomenclature:
        repo_nomenclature = Nomenclature(name=name, ekn=ekn, guid=uuid4(), is_archived=False)
        db_session_in_active_transaction.add(repo_nomenclature)
        await db_session_in_active_transaction.flush()
        return repo_nomenclature

    return _insert


@pytest.fixture
def product_groups_insert_parent(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[[str], Awaitable[ProductGroupParent]]:
    async def _insert(name: str, nested_depth: int = 0) -> ProductGroupParent:
        repo_product_group_parent = ProductGroupParent(
            name=name,
            nested_depth=nested_depth,
            guid=uuid4(),
            is_archived=False,
        )
        db_session_in_active_transaction.add(repo_product_group_parent)
        await db_session_in_active_transaction.flush()
        return repo_product_group_parent

    return _insert


@pytest.fixture
def product_groups_insert_product_group(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[[str], Awaitable[ProductGroup]]:
    async def _insert(
        name: str,
        is_all_products_required: bool = True,
        parent_id: int | None = None,
        nomenclatures: list[Nomenclature] | None = None,
    ) -> ProductGroup:
        if nomenclatures is None:
            nomenclatures = []
        repo_product_group = ProductGroup(
            name=name,
            is_all_products_required=is_all_products_required,
            parent_id=parent_id,
            is_external=False,
            is_archived=False,
            guid=uuid4(),
        )
        db_session_in_active_transaction.add(repo_product_group)
        repo_product_group.nomenclatures = nomenclatures
        await db_session_in_active_transaction.flush()
        return repo_product_group

    return _insert
