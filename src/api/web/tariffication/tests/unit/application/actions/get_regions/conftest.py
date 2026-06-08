from __future__ import annotations

import itertools

import pytest

from src.api.web.tariffication.application.actions.get_regions.query import GetRegionsQuery
from src.api.web.tariffication.application.actions.get_regions.sorting_enum import RegionsSortingEnum
from src.shared_kernel.application.pagination import PageSizePagination


@pytest.fixture
def create_region_in_memory_row():
    id_counter = itertools.count(1)

    def _factory(
        id: int | None = None,
        name: str = 'Тестовый регион',
        parent_id: int | None = None,
    ) -> dict[str, str | int | None]:
        row_id = id if id is not None else next(id_counter)
        return {
            'id': row_id,
            'name': name,
            'parent_id': parent_id,
        }

    return _factory


@pytest.fixture
def get_regions_query():
    def _factory(
        parent_id: int | None = None,
        search_str: str | None = None,
        page: int = 1,
        size: int = 100,
        sort_fields: list[RegionsSortingEnum] | None = None,
    ) -> GetRegionsQuery:
        return GetRegionsQuery(
            parent_id=parent_id,
            search_str=search_str,
            pagination=PageSizePagination(page=page, size=size),
            sort_fields=sort_fields,
        )

    return _factory
