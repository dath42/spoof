from __future__ import annotations

import itertools

import pytest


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
