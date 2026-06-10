from typing import Any

import pytest


@pytest.fixture
def get_additional_transport_expenses_input_query_factory():
    def _factory(
        search_str: str | None = None,
        parent_id: int | None = None,
        is_archived: bool | None = None,
        page_number: int = 1,
        page_size: int = 10,
    ) -> list[tuple[str, Any]]:
        params = [
            ('page', page_number),
            ('size', page_size),
        ]
        if parent_id:
            params.append(('parentID', parent_id))
        if search_str:
            params.append(('searchStr', search_str))
        if is_archived is not None:
            params.append(('isArchived', is_archived))
        return params

    return _factory
