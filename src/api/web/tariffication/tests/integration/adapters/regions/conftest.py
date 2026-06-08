from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import uuid4

import pytest

from src.api.web.tariffication.application.actions.get_regions.sorting_enum import RegionsSortingEnum
from src.api.web.tariffication.application.repo_dto.regions import GetRegionsRepoInput
from src.shared_kernel.application.pagination import PageSizePagination
from src.tariffication.adapters.db.models.reference_books import Region
from src.tariffication.domain.enums import RegionTypesEnum


if TYPE_CHECKING:
    from uuid import UUID

    from sqlalchemy.ext.asyncio import AsyncSession


@pytest.fixture
def create_region(db_session_in_active_transaction: AsyncSession):
    async def _factory(
        name: str = 'Тестовый регион',
        nested_depth: int = 0,
        parent: Region | None = None,
        guid: UUID | None = None,
        type: RegionTypesEnum = RegionTypesEnum.FEDIRAL_DISTRICT,
        latitude: str = '55.0',
        longitude: str = '37.0',
        is_archived: bool = False,
    ) -> Region:
        region = Region(
            name=name,
            nested_depth=nested_depth,
            parent=parent,
            guid=guid or uuid4(),
            type=type,
            latitude=latitude,
            longitude=longitude,
            is_archived=is_archived,
        )
        db_session_in_active_transaction.add(region)
        await db_session_in_active_transaction.flush()
        return region

    return _factory


@pytest.fixture
def get_regions_repo_input():
    def _factory(
        parent_id: int | None = None,
        search_str: str | None = None,
        page: int = 1,
        size: int = 100,
        sort_fields: list[RegionsSortingEnum] | None = None,
    ) -> GetRegionsRepoInput:
        return GetRegionsRepoInput(
            parent_id=parent_id,
            search_str=search_str,
            pagination=PageSizePagination(page=page, size=size),
            sort_fields=sort_fields,
        )

    return _factory
