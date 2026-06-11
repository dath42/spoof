from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from src.api.web.tariffication.adapters.repositories.cartographic_polygons import (
    CartographicPolygonsForReadInMemoryRepo,
)
from src.api.web.tariffication.application.actions.get_cartographic_polygons.action import GetCartographicPolygonsAction
from src.api.web.tariffication.application.actions.get_cartographic_polygons.sorting_enum import (
    CartographicPolygonsSortingEnum,
)
from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.application.abstract_logger import StubLogger


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_cartographic_polygons.result import (
        GetCartographicPolygonsResult,
    )


class TestGetCartographicPolygonsAction:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = CartographicPolygonsForReadInMemoryRepo()
        self.action = GetCartographicPolygonsAction(
            repo=self.repo,
            uow=AsyncInMemoryUnitOfWork(),
            logger=StubLogger(),
        )

    @pytest.mark.asyncio
    async def test_execute_query__proper_call__returned_expected(
        self,
        create_cartographic_polygon_in_memory_row,
        get_cartographic_polygons_query,
    ):
        # arrange
        cartographic_polygon_01 = create_cartographic_polygon_in_memory_row(id=1, name='Полигон 1')
        cartographic_polygon_02 = create_cartographic_polygon_in_memory_row(id=2, name='Полигон 2')
        cartographic_polygon_03 = create_cartographic_polygon_in_memory_row(id=3, name='Полигон 3')
        self.repo.cartographic_polygons = [cartographic_polygon_01, cartographic_polygon_02, cartographic_polygon_03]

        # act
        action_result: GetCartographicPolygonsResult = await self.action.execute_query(
            query=get_cartographic_polygons_query(),
        )

        # assert
        assert action_result.total_count == 3
        assert len(action_result.cartographic_polygons) == 3
        assert action_result.cartographic_polygons[0].id == cartographic_polygon_01['id']
        assert action_result.cartographic_polygons[0].name == cartographic_polygon_01['name']
        assert action_result.cartographic_polygons[0].priority == cartographic_polygon_01['priority']
        assert action_result.cartographic_polygons[0].is_archived == cartographic_polygon_01['is_archived']
        assert action_result.cartographic_polygons[0].delivery_place.id == cartographic_polygon_01['region_id']
        assert action_result.cartographic_polygons[0].delivery_place.name == cartographic_polygon_01['region_name']
        assert action_result.cartographic_polygons[1].id == cartographic_polygon_02['id']
        assert action_result.cartographic_polygons[2].id == cartographic_polygon_03['id']

    @pytest.mark.asyncio
    async def test_execute_query__pagination__returned_expected(
        self,
        create_cartographic_polygon_in_memory_row,
        get_cartographic_polygons_query,
    ):
        # arrange
        cartographic_polygon_a = create_cartographic_polygon_in_memory_row(id=1, name='Полигон А')
        cartographic_polygon_b = create_cartographic_polygon_in_memory_row(id=2, name='Полигон Б')
        cartographic_polygon_v = create_cartographic_polygon_in_memory_row(id=3, name='Полигон В')
        self.repo.cartographic_polygons = [cartographic_polygon_a, cartographic_polygon_b, cartographic_polygon_v]

        # act
        action_result: GetCartographicPolygonsResult = await self.action.execute_query(
            query=get_cartographic_polygons_query(
                page=2,
                size=2,
                sort_fields=(CartographicPolygonsSortingEnum.NAME,),
            ),
        )

        # assert
        assert action_result.total_count == 3
        assert len(action_result.cartographic_polygons) == 1
        assert action_result.cartographic_polygons[0].name == 'Полигон В'

    @pytest.mark.asyncio
    async def test_execute_query__filter_by_name__returned_expected(
        self,
        create_cartographic_polygon_in_memory_row,
        get_cartographic_polygons_query,
    ):
        # arrange
        matched_cartographic_polygon = create_cartographic_polygon_in_memory_row(name='Московский полигон')
        other_cartographic_polygon = create_cartographic_polygon_in_memory_row(name='Ленинградский полигон')
        self.repo.cartographic_polygons = [matched_cartographic_polygon, other_cartographic_polygon]

        # act
        action_result: GetCartographicPolygonsResult = await self.action.execute_query(
            query=get_cartographic_polygons_query(search_str='осКоВ'),
        )

        # assert
        assert action_result.total_count == 1
        assert len(action_result.cartographic_polygons) == 1
        assert action_result.cartographic_polygons[0].id == matched_cartographic_polygon['id']
        assert action_result.cartographic_polygons[0].name == matched_cartographic_polygon['name']

    @pytest.mark.asyncio
    async def test_execute_query__sort_by_name_desc__returned_expected(
        self,
        create_cartographic_polygon_in_memory_row,
        get_cartographic_polygons_query,
    ):
        # arrange
        cartographic_polygon_01 = create_cartographic_polygon_in_memory_row(name='Полигон А')
        cartographic_polygon_02 = create_cartographic_polygon_in_memory_row(name='Полигон Я')
        self.repo.cartographic_polygons = [cartographic_polygon_01, cartographic_polygon_02]

        # act
        action_result: GetCartographicPolygonsResult = await self.action.execute_query(
            query=get_cartographic_polygons_query(sort_fields=(CartographicPolygonsSortingEnum.NAME_DESC,)),
        )

        # assert
        assert action_result.total_count == 2
        assert len(action_result.cartographic_polygons) == 2
        assert action_result.cartographic_polygons[0].name == 'Полигон Я'
        assert action_result.cartographic_polygons[1].name == 'Полигон А'
