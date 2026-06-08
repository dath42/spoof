from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import uuid4

import pytest

from src.tariffication.adapters.db.models.extra_services_rates import CartographicPolygon, CartographicPolygonParent
from src.tariffication.adapters.db.models.reference_books import Region
from src.tariffication.domain.enums import RegionTypesEnum, VehicleTypesEnum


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
    ) -> Region:
        region = Region(
            name=name,
            nested_depth=nested_depth,
            parent=parent,
            guid=guid or uuid4(),
            type=type,
            latitude=latitude,
            longitude=longitude,
            is_archived=False,
        )
        db_session_in_active_transaction.add(region)
        await db_session_in_active_transaction.flush()
        return region

    return _factory


@pytest.fixture
def create_cartographic_polygon_parent(db_session_in_active_transaction: AsyncSession):
    async def _factory(
        name: str = 'Папка для картографического полигона',
        nested_depth: int = 0,
        parent: CartographicPolygonParent | None = None,
        **kwargs,
    ) -> CartographicPolygonParent:
        cartographic_polygon_parent = CartographicPolygonParent(
            name=name,
            nested_depth=nested_depth,
            parent=parent,
            **kwargs,
        )
        db_session_in_active_transaction.add(cartographic_polygon_parent)
        await db_session_in_active_transaction.flush()
        return cartographic_polygon_parent

    return _factory


@pytest.fixture
def create_cartographic_polygon(
    db_session_in_active_transaction: AsyncSession,
    create_region,
):
    async def _factory(
        name: str = 'Тестовый полигон',
        region: Region | None = None,
        parent: CartographicPolygonParent | None = None,
        polygon: str = (
            '[39.88728552138921,43.48970585633234],[39.98238592422051,43.492455392335785],'
            '[40.00753431594475,43.43350023759072],[40.015709689022295,43.417501094006106],'
            '[40.00259905135711,43.395489450527705],[39.88797216689702,43.481206493530514]'
        ),
    ) -> CartographicPolygon:
        if region is None:
            region = await create_region()

        cartographic_polygon = CartographicPolygon(
            name=name,
            region=region,
            parent=parent,
            guid=uuid4(),
            is_external=False,
            is_archived=False,
            vehicle_type=VehicleTypesEnum.AUTO,
            priority=1,
            polygon=polygon,
        )
        db_session_in_active_transaction.add(cartographic_polygon)
        await db_session_in_active_transaction.flush()
        return cartographic_polygon

    return _factory
