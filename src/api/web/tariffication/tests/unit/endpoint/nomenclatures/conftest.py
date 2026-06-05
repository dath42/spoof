from typing import Any

import pytest

from src.api.web.tariffication.application.actions.get_nomenclatures.query import NomenclatureSortingEnum


@pytest.fixture
def get_nomenclatures_input_query_factory():
    def _factory(
        search_str: str | None = None,
        parent_id: int | None = None,
        page_number: int = 1,
        page_size: int = 10,
        sort_fields: list[NomenclatureSortingEnum] | None = None,
    ) -> list[tuple[str, Any]]:
        sorting = [('sortFields', f.value) for f in sort_fields or []] if sort_fields else []
        params = [
            ('page', page_number),
            ('size', page_size),
            *sorting,
        ]
        if parent_id:
            params.append(('parentID', parent_id))
        if search_str:
            params.append(('searchStr', search_str))
        return params

    return _factory
