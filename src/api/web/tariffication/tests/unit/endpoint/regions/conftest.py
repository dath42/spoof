from __future__ import annotations

import itertools

import pytest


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
