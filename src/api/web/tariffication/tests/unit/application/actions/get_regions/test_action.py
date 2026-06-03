from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from src.api.web.tariffication.adapters.repo import TarifficationForReadInMemoryRepo
from src.api.web.tariffication.application.actions.get_regions.action import GetRegionsAction
from src.api.web.tariffication.application.actions.get_regions.sorting_enum import RegionsSortingEnum
from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.application.abstract_logger import StubLogger


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_regions.result import GetRegionsResult


class TestGetRegionsAction:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = TarifficationForReadInMemoryRepo()
        self.action = GetRegionsAction(repo=self.repo, uow=AsyncInMemoryUnitOfWork(), logger=StubLogger())

    @pytest.mark.asyncio
    async def test_execute_query__proper_call__returned_expected(
        self,
        create_region_in_memory_row,
        get_regions_query,
    ):
        # arrange
        region_01 = create_region_in_memory_row(id=1, name='Регион 1')
        region_02 = create_region_in_memory_row(id=2, name='Регион 2')
        region_03 = create_region_in_memory_row(id=3, name='Регион 3')
        self.repo.regions.extend([region_01, region_02, region_03])

        # act
        action_result: GetRegionsResult = await self.action.execute_query(query=get_regions_query())

        # assert
        assert action_result.total_count == 3
        assert len(action_result.regions) == 3
        assert action_result.regions[0].id == region_01['id']
        assert action_result.regions[0].name == region_01['name']
        assert action_result.regions[1].id == region_02['id']
        assert action_result.regions[1].name == region_02['name']
        assert action_result.regions[2].id == region_03['id']
        assert action_result.regions[2].name == region_03['name']

    @pytest.mark.asyncio
    async def test_execute_query__pagination__returned_expected(
        self,
        create_region_in_memory_row,
        get_regions_query,
    ):
        # arrange
        self.repo.regions.extend(
            [
                create_region_in_memory_row(id=1, name='Регион А'),
                create_region_in_memory_row(id=2, name='Регион Б'),
                create_region_in_memory_row(id=3, name='Регион В'),
            ],
        )

        # act
        action_result: GetRegionsResult = await self.action.execute_query(
            query=get_regions_query(page=2, size=2, sort_fields=[RegionsSortingEnum.NAME]),
        )

        # assert
        assert action_result.total_count == 3
        assert len(action_result.regions) == 1
        assert action_result.regions[0].name == 'Регион В'

    @pytest.mark.asyncio
    async def test_execute_query__filter_by_name__returned_expected(
        self,
        create_region_in_memory_row,
        get_regions_query,
    ):
        # arrange
        matched_region = create_region_in_memory_row(name='Московская область')
        self.repo.regions.extend(
            [
                matched_region,
                create_region_in_memory_row(name='Ленинградская область'),
            ],
        )

        # act
        action_result: GetRegionsResult = await self.action.execute_query(
            query=get_regions_query(search_str='осКоВ'),
        )

        # assert
        assert action_result.total_count == 1
        assert len(action_result.regions) == 1
        assert action_result.regions[0].id == matched_region['id']
        assert action_result.regions[0].name == matched_region['name']

    @pytest.mark.asyncio
    async def test_execute_query__sort_by_name_desc__returned_expected(
        self,
        create_region_in_memory_row,
        get_regions_query,
    ):
        # arrange
        self.repo.regions.extend(
            [
                create_region_in_memory_row(name='Регион А'),
                create_region_in_memory_row(name='Регион Я'),
            ],
        )

        # act
        action_result: GetRegionsResult = await self.action.execute_query(
            query=get_regions_query(sort_fields=[RegionsSortingEnum.NAME_DESC]),
        )

        # assert
        assert action_result.total_count == 2
        assert len(action_result.regions) == 2
        assert action_result.regions[0].name == 'Регион Я'
        assert action_result.regions[1].name == 'Регион А'
