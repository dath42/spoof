from __future__ import annotations

import itertools

import pytest

from src.api.web.tariffication.application.actions.get_product_groups.query import GetProductGroupsQuery
from src.api.web.tariffication.application.actions.get_product_groups.sorting_enum import ProductGroupsSortingEnum
from src.shared_kernel.application.pagination import PageSizePagination


@pytest.fixture
def create_product_group_in_memory_row():
    id_counter = itertools.count(1)

    def _factory(
        id: int | None = None,
        name: str = 'Тестовая группа продуктов',
        parent_id: int | None = None,
        is_archived: bool = False,
    ) -> dict[str, str | int | bool | None]:
        row_id = id if id is not None else next(id_counter)
        return {
            'id': row_id,
            'name': name,
            'parent_id': parent_id,
            'is_archived': is_archived,
        }

    return _factory


@pytest.fixture
def get_product_groups_query():
    def _factory(
        parent_id: int | None = None,
        search_str: str | None = None,
        is_archived: bool | None = None,
        page: int = 1,
        size: int = 100,
        sort_fields: tuple[ProductGroupsSortingEnum] | None = None,
    ) -> GetProductGroupsQuery:
        return GetProductGroupsQuery(
            parent_id=parent_id,
            search_str=search_str,
            is_archived=is_archived,
            pagination=PageSizePagination(page=page, size=size),
            sort_fields=sort_fields,
        )

    return _factory
