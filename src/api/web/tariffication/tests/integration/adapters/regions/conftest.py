from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import uuid4

import pytest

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
