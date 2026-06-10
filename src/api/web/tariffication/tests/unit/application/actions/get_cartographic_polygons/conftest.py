from __future__ import annotations

import itertools

import pytest

from src.api.web.tariffication.application.actions.get_cartographic_polygons.query import GetCartographicPolygonsQuery
from src.api.web.tariffication.application.actions.get_cartographic_polygons.sorting_enum import (
    CartographicPolygonsSortingEnum,
)
from src.shared_kernel.application.pagination import PageSizePagination


@pytest.fixture
def create_cartographic_polygon_in_memory_row():
    id_counter = itertools.count(1)
    region_id_counter = itertools.count(1)

    def _factory(
        id: int | None = None,
        name: str = 'Тестовый полигон',
        parent_id: int | None = None,
        region_id: int | None = None,
        region_name: str = 'Тестовый регион',
        priority: int = 1,
        is_archived: bool = False,
    ) -> dict[str, str | int | bool | None]:
        row_id = id if id is not None else next(id_counter)
        row_region_id = region_id if region_id is not None else next(region_id_counter)
        return {
            'id': row_id,
            'name': name,
            'parent_id': parent_id,
            'region_id': row_region_id,
            'region_name': region_name,
            'priority': priority,
            'is_archived': is_archived,
        }

    return _factory


@pytest.fixture
def get_cartographic_polygons_query():
    def _factory(
        parent_id: int | None = None,
        search_str: str | None = None,
        is_archived: bool | None = None,
        region_id: int | None = None,
        page: int = 1,
        size: int = 100,
        sort_fields: tuple[CartographicPolygonsSortingEnum] | None = None,
    ) -> GetCartographicPolygonsQuery:
        return GetCartographicPolygonsQuery(
            parent_id=parent_id,
            search_str=search_str,
            is_archived=is_archived,
            region_id=region_id,
            pagination=PageSizePagination(page=page, size=size),
            sort_fields=sort_fields,
        )

    return _factory
