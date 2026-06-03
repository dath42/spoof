from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from src.api.web.tariffication.adapters.repo import TarifficationForReadAlchemyRepo
from src.api.web.tariffication.adapters.repositories.regions import RegionsForReadAlchemyRepo
from src.api.web.tariffication.application.actions.get_regions.sorting_enum import RegionsSortingEnum
from src.api.web.tariffication.application.repo_dto.regions import GetRegionParentsRepoInput
from src.config import settings
from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager
from src.tariffication.adapters.db.models.reference_books import Region
from src.tariffication.domain.enums import RegionTypesEnum


if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

    from src.api.web.tariffication.application.repo_dto.regions import RegionParentsRepoOutput, RegionsRepoOutput


class TestRegionsForReadAlchemyRepo:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = TarifficationForReadAlchemyRepo(session_manager=AsyncAlchemySessionManager())

    @pytest.mark.asyncio
    async def test_get_region_parents__proper_call__proper_nested_structure_returned(
        self,
        db_session_in_active_transaction: AsyncSession,
        create_region,
        assert_num_queries,
    ):
        # arrange
        region_level_0_01: Region = await create_region(
            name='Регион_0_01',
            nested_depth=0,
            parent=None,
            type=None,
        )
        region_level_0_02: Region = await create_region(
            name='Регион_0_02',
            nested_depth=0,
            parent=None,
            type=RegionTypesEnum.COUNTRY,
        )
        region_level_1_01: Region = await create_region(
            name='Регион_1_01',
            nested_depth=1,
            parent=region_level_0_01,
            type=RegionTypesEnum.DISTRICT,
        )
        region_level_1_02: Region = await create_region(
            name='Регион_1_02',
            nested_depth=1,
            parent=region_level_0_01,
            type=RegionTypesEnum.REGION,
        )
        region_level_2_01: Region = await create_region(
            name='Регион_2_01',
            nested_depth=2,
            parent=region_level_1_01,
            type=RegionTypesEnum.CITY,
        )
        region_level_2_02: Region = await create_region(
            name='Регион_2_02',
            nested_depth=2,
            parent=region_level_1_02,
            type=RegionTypesEnum.TOWN,
        )
        region_level_3_01: Region = await create_region(
            name='Регион_3_01',
            nested_depth=3,
            parent=region_level_2_02,
            type=RegionTypesEnum.CITY,
        )
        region_level_3_02: Region = await create_region(
            name='Регион_3_02',
            nested_depth=3,
            parent=region_level_2_02,
            type=RegionTypesEnum.TOWN,
        )
        region_level_3_03: Region = await create_region(
            name='Регион_3_03',
            nested_depth=3,
            parent=region_level_2_02,
            type=RegionTypesEnum.FEDIRAL_DISTRICT,
        )

        # act
        async with assert_num_queries(1):
            result_dto: RegionParentsRepoOutput = await self.repo.get_region_parents(
                dto=GetRegionParentsRepoInput(max_nesting_depth=settings.tariffication_dictionaries.max_nesting_depth),
            )

        # assert
        assert len(result_dto.regions) == 2

        assert result_dto.regions[0].id == region_level_0_01.id
        assert result_dto.regions[0].name == region_level_0_01.name
        assert result_dto.regions[0].is_allowed_for_query == (
            region_level_0_01.type in RegionsForReadAlchemyRepo.REGION_TYPES_WHICH_QUERY_IS_ALLOWED_FOR
        )
        assert len(result_dto.regions[0].regions) == 2

        assert result_dto.regions[1].id == region_level_0_02.id
        assert result_dto.regions[1].name == region_level_0_02.name
        assert result_dto.regions[1].is_allowed_for_query == (
            region_level_0_02.type in RegionsForReadAlchemyRepo.REGION_TYPES_WHICH_QUERY_IS_ALLOWED_FOR
        )
        assert not result_dto.regions[1].regions

        region_child_level_1_01_dto = result_dto.regions[0].regions[0]
        assert region_child_level_1_01_dto.id == region_level_1_01.id
        assert region_child_level_1_01_dto.name == region_level_1_01.name
        assert region_child_level_1_01_dto.is_allowed_for_query == (
            region_level_1_01.type in RegionsForReadAlchemyRepo.REGION_TYPES_WHICH_QUERY_IS_ALLOWED_FOR
        )
        assert len(region_child_level_1_01_dto.regions) == 1

        region_child_level_1_02_dto = result_dto.regions[0].regions[1]
        assert region_child_level_1_02_dto.id == region_level_1_02.id
        assert region_child_level_1_02_dto.name == region_level_1_02.name
        assert region_child_level_1_02_dto.is_allowed_for_query == (
            region_level_1_02.type in RegionsForReadAlchemyRepo.REGION_TYPES_WHICH_QUERY_IS_ALLOWED_FOR
        )
        assert len(region_child_level_1_02_dto.regions) == 1

        region_child_level_2_01_dto = region_child_level_1_01_dto.regions[0]
        assert region_child_level_2_01_dto.id == region_level_2_01.id
        assert region_child_level_2_01_dto.name == region_level_2_01.name
        assert region_child_level_2_01_dto.is_allowed_for_query == (
            region_level_2_01.type in RegionsForReadAlchemyRepo.REGION_TYPES_WHICH_QUERY_IS_ALLOWED_FOR
        )
        assert not region_child_level_2_01_dto.regions

        region_child_level_2_02_dto = region_child_level_1_02_dto.regions[0]
        assert region_child_level_2_02_dto.id == region_level_2_02.id
        assert region_child_level_2_02_dto.name == region_level_2_02.name
        assert region_child_level_2_02_dto.is_allowed_for_query == (
            region_level_2_02.type in RegionsForReadAlchemyRepo.REGION_TYPES_WHICH_QUERY_IS_ALLOWED_FOR
        )
        assert len(region_child_level_2_02_dto.regions) == 3

        region_child_level_3_01_dto = region_child_level_2_02_dto.regions[0]
        assert region_child_level_3_01_dto.id == region_level_3_01.id
        assert region_child_level_3_01_dto.name == region_level_3_01.name
        assert region_child_level_3_01_dto.is_allowed_for_query == (
            region_level_3_01.type in RegionsForReadAlchemyRepo.REGION_TYPES_WHICH_QUERY_IS_ALLOWED_FOR
        )
        assert not region_child_level_3_01_dto.regions

        region_child_level_3_02_dto = region_child_level_2_02_dto.regions[1]
        assert region_child_level_3_02_dto.id == region_level_3_02.id
        assert region_child_level_3_02_dto.name == region_level_3_02.name
        assert region_child_level_3_02_dto.is_allowed_for_query == (
            region_level_3_02.type in RegionsForReadAlchemyRepo.REGION_TYPES_WHICH_QUERY_IS_ALLOWED_FOR
        )
        assert not region_child_level_3_02_dto.regions

        region_child_level_3_03_dto = region_child_level_2_02_dto.regions[2]
        assert region_child_level_3_03_dto.id == region_level_3_03.id
        assert region_child_level_3_03_dto.name == region_level_3_03.name
        assert region_child_level_3_03_dto.is_allowed_for_query == (
            region_level_3_03.type in RegionsForReadAlchemyRepo.REGION_TYPES_WHICH_QUERY_IS_ALLOWED_FOR
        )
        assert not region_child_level_3_03_dto.regions

    @pytest.mark.asyncio
    async def test_get_regions__proper_call__returned_expected(
        self,
        create_region,
        get_regions_repo_input,
        assert_num_queries,
    ):
        # arrange
        region_01: Region = await create_region(name='Регион 1')
        region_02: Region = await create_region(name='Регион 2')
        region_03: Region = await create_region(name='Регион 3')

        # act
        async with assert_num_queries(2):
            result_dto: RegionsRepoOutput = await self.repo.get_regions(get_regions_repo_input())

        # assert
        assert result_dto.total_count == 3
        assert len(result_dto.regions) == 3
        assert result_dto.regions[0].id == region_01.id
        assert result_dto.regions[0].name == region_01.name
        assert result_dto.regions[1].id == region_02.id
        assert result_dto.regions[1].name == region_02.name
        assert result_dto.regions[2].id == region_03.id
        assert result_dto.regions[2].name == region_03.name

    @pytest.mark.asyncio
    async def test_get_regions__nothing_found__returned_empty(
        self,
        get_regions_repo_input,
        assert_num_queries,
    ):
        # act
        async with assert_num_queries(2):
            result_dto: RegionsRepoOutput = await self.repo.get_regions(get_regions_repo_input())

        # assert
        assert result_dto.total_count == 0
        assert not result_dto.regions

    @pytest.mark.asyncio
    async def test_get_regions__filter_by_name__returned_expected(
        self,
        create_region,
        get_regions_repo_input,
        assert_num_queries,
    ):
        # arrange
        matched_region: Region = await create_region(name='Московская область')
        await create_region(name='Ленинградская область')

        # act
        async with assert_num_queries(2):
            result_dto: RegionsRepoOutput = await self.repo.get_regions(get_regions_repo_input(search_str='осКоВ'))

        # assert
        assert result_dto.total_count == 1
        assert len(result_dto.regions) == 1
        assert result_dto.regions[0].id == matched_region.id
        assert result_dto.regions[0].name == matched_region.name

    @pytest.mark.asyncio
    async def test_get_regions__filter_by_parent_id__returned_expected(
        self,
        create_region,
        get_regions_repo_input,
        assert_num_queries,
    ):
        # arrange
        parent_region: Region = await create_region(name='Родитель')
        child_region_01: Region = await create_region(name='Дочерний_01', nested_depth=1, parent=parent_region)
        child_region_02: Region = await create_region(name='Дочерний_02', nested_depth=1, parent=parent_region)
        other_parent: Region = await create_region(name='Другой родитель')
        await create_region(name='Чужой дочерний', nested_depth=1, parent=other_parent)

        # act
        async with assert_num_queries(2):
            result_dto: RegionsRepoOutput = await self.repo.get_regions(
                get_regions_repo_input(
                    parent_id=parent_region.id,
                    sort_fields=[RegionsSortingEnum.NAME],
                ),
            )

        # assert
        assert result_dto.total_count == 2
        assert len(result_dto.regions) == 2
        assert result_dto.regions[0].id == child_region_01.id
        assert result_dto.regions[0].name == child_region_01.name
        assert result_dto.regions[1].id == child_region_02.id
        assert result_dto.regions[1].name == child_region_02.name

    @pytest.mark.asyncio
    async def test_get_regions__filter_both_by_name_and_parent_id__returned_expected(
        self,
        create_region,
        get_regions_repo_input,
        assert_num_queries,
    ):
        # arrange
        parent_region: Region = await create_region(name='Родитель')
        matched_child: Region = await create_region(
            name='Дочерний Москва',
            nested_depth=1,
            parent=parent_region,
        )
        await create_region(
            name='Дочерний Петербург',
            nested_depth=1,
            parent=parent_region,
        )

        # act
        async with assert_num_queries(2):
            result_dto: RegionsRepoOutput = await self.repo.get_regions(
                get_regions_repo_input(
                    parent_id=parent_region.id,
                    search_str='моск',
                ),
            )

        # assert
        assert result_dto.total_count == 1
        assert len(result_dto.regions) == 1
        assert result_dto.regions[0].id == matched_child.id
        assert result_dto.regions[0].name == matched_child.name

    @pytest.mark.asyncio
    async def test_get_regions__sort_by_name_desc__returned_expected(
        self,
        create_region,
        get_regions_repo_input,
        assert_num_queries,
    ):
        # arrange
        await create_region(name='Регион А')
        await create_region(name='Регион Я')

        # act
        async with assert_num_queries(2):
            result_dto: RegionsRepoOutput = await self.repo.get_regions(
                get_regions_repo_input(sort_fields=[RegionsSortingEnum.NAME_DESC]),
            )

        # assert
        assert result_dto.total_count == 2
        assert len(result_dto.regions) == 2
        assert result_dto.regions[0].name == 'Регион Я'
        assert result_dto.regions[1].name == 'Регион А'

    @pytest.mark.asyncio
    async def test_get_regions__sort_by_code_desc__returned_expected(
        self,
        create_region,
        get_regions_repo_input,
        assert_num_queries,
    ):
        # arrange
        first_region = await create_region(name='Первый')
        second_region = await create_region(name='Второй')

        # act
        async with assert_num_queries(2):
            result_dto: RegionsRepoOutput = await self.repo.get_regions(
                get_regions_repo_input(sort_fields=[RegionsSortingEnum.CODE_DESC]),
            )

        # assert
        assert result_dto.total_count == 2
        assert len(result_dto.regions) == 2
        assert result_dto.regions[0].id == second_region.id
        assert result_dto.regions[1].id == first_region.id

    @pytest.mark.asyncio
    async def test_get_regions__pagination__returned_expected(
        self,
        create_region,
        get_regions_repo_input,
        assert_num_queries,
    ):
        # arrange
        await create_region(name='Регион А')
        await create_region(name='Регион Б')
        await create_region(name='Регион В')

        # act
        async with assert_num_queries(2):
            result_dto: RegionsRepoOutput = await self.repo.get_regions(
                get_regions_repo_input(page=2, size=2, sort_fields=[RegionsSortingEnum.NAME]),
            )

        # assert
        assert result_dto.total_count == 3
        assert len(result_dto.regions) == 1
        assert result_dto.regions[0].name == 'Регион В'
