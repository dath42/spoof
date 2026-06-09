from __future__ import annotations

import itertools

import pytest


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
