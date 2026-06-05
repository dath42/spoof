from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
import sqlalchemy as sa

from src.api.web.tariffication.adapters.repo import TarifficationForReadAlchemyRepo
from src.api.web.tariffication.adapters.repositories.regions import RegionsForReadAlchemyRepo
from src.api.web.tariffication.application.repo_dto.regions import GetRegionParentsRepoInput
from src.config import settings
from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager
from src.tariffication.adapters.db.models.extra_services_rates import GeographicRule
from src.tariffication.adapters.db.models.reference_books import Region
from src.tariffication.domain.enums import RegionTypesEnum


if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

    from src.api.web.tariffication.application.repo_dto.regions import RegionParentsRepoOutput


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
        await db_session_in_active_transaction.execute(sa.delete(GeographicRule))
        await db_session_in_active_transaction.execute(sa.delete(Region))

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
