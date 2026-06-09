from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from src.api.web.tariffication.adapters.repositories.product_groups import ProductGroupsForReadInMemoryRepo
from src.api.web.tariffication.application.actions.get_product_groups.action import GetProductGroupsAction
from src.api.web.tariffication.application.actions.get_product_groups.sorting_enum import ProductGroupsSortingEnum
from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.application.abstract_logger import StubLogger


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_product_groups.result import GetProductGroupsResult


class TestGetProductGroupsAction:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = ProductGroupsForReadInMemoryRepo()
        self.action = GetProductGroupsAction(repo=self.repo, uow=AsyncInMemoryUnitOfWork(), logger=StubLogger())

    @pytest.mark.asyncio
    async def test_execute_query__proper_call__returned_expected(
        self,
        create_product_group_in_memory_row,
        get_product_groups_query,
    ):
        # arrange
        product_group_01 = create_product_group_in_memory_row(id=1, name='Группа 1')
        product_group_02 = create_product_group_in_memory_row(id=2, name='Группа 2')
        product_group_03 = create_product_group_in_memory_row(id=3, name='Группа 3')
        self.repo.product_groups.update(
            {
                product_group_01['id']: product_group_01,
                product_group_02['id']: product_group_02,
                product_group_03['id']: product_group_03,
            },
        )

        # act
        action_result: GetProductGroupsResult = await self.action.execute_query(query=get_product_groups_query())

        # assert
        assert action_result.total_count == 3
        assert len(action_result.product_groups) == 3
        assert action_result.product_groups[0].id == product_group_01['id']
        assert action_result.product_groups[0].name == product_group_01['name']
        assert action_result.product_groups[1].id == product_group_02['id']
        assert action_result.product_groups[1].name == product_group_02['name']
        assert action_result.product_groups[2].id == product_group_03['id']
        assert action_result.product_groups[2].name == product_group_03['name']

    @pytest.mark.asyncio
    async def test_execute_query__pagination__returned_expected(
        self,
        create_product_group_in_memory_row,
        get_product_groups_query,
    ):
        # arrange
        product_group_a = create_product_group_in_memory_row(id=1, name='Группа А')
        product_group_b = create_product_group_in_memory_row(id=2, name='Группа Б')
        product_group_v = create_product_group_in_memory_row(id=3, name='Группа В')
        self.repo.product_groups.update(
            {
                product_group_a['id']: product_group_a,
                product_group_b['id']: product_group_b,
                product_group_v['id']: product_group_v,
            },
        )

        # act
        action_result: GetProductGroupsResult = await self.action.execute_query(
            query=get_product_groups_query(page=2, size=2, sort_fields=(ProductGroupsSortingEnum.NAME,)),
        )

        # assert
        assert action_result.total_count == 3
        assert len(action_result.product_groups) == 1
        assert action_result.product_groups[0].name == 'Группа В'

    @pytest.mark.asyncio
    async def test_execute_query__filter_by_name__returned_expected(
        self,
        create_product_group_in_memory_row,
        get_product_groups_query,
    ):
        # arrange
        matched_product_group = create_product_group_in_memory_row(name='Московская группа')
        other_product_group = create_product_group_in_memory_row(name='Ленинградская группа')
        self.repo.product_groups.update(
            {
                matched_product_group['id']: matched_product_group,
                other_product_group['id']: other_product_group,
            },
        )

        # act
        action_result: GetProductGroupsResult = await self.action.execute_query(
            query=get_product_groups_query(search_str='осКоВ'),
        )

        # assert
        assert action_result.total_count == 1
        assert len(action_result.product_groups) == 1
        assert action_result.product_groups[0].id == matched_product_group['id']
        assert action_result.product_groups[0].name == matched_product_group['name']

    @pytest.mark.asyncio
    async def test_execute_query__sort_by_name_desc__returned_expected(
        self,
        create_product_group_in_memory_row,
        get_product_groups_query,
    ):
        # arrange
        product_group_01 = create_product_group_in_memory_row(name='Группа А')
        product_group_02 = create_product_group_in_memory_row(name='Группа Я')
        self.repo.product_groups.update(
            {
                product_group_01['id']: product_group_01,
                product_group_02['id']: product_group_02,
            },
        )

        # act
        action_result: GetProductGroupsResult = await self.action.execute_query(
            query=get_product_groups_query(sort_fields=(ProductGroupsSortingEnum.NAME_DESC,)),
        )

        # assert
        assert action_result.total_count == 2
        assert len(action_result.product_groups) == 2
        assert action_result.product_groups[0].name == 'Группа Я'
        assert action_result.product_groups[1].name == 'Группа А'
