from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from src.api.web.tariffication.adapters.repo import TarifficationForReadInMemoryRepo
from src.api.web.tariffication.application.actions.get_region_parents.action import GetRegionParentsAction
from src.api.web.tariffication.application.actions.get_region_parents.query import GetRegionParentsQuery
from src.api.web.tariffication.application.config import TarifficationApiApplicationConfig
from src.api.web.tariffication.application.repo_dto.regions import RegionParentRepoDTO, RegionParentsRepoOutput
from src.config import settings
from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.application.abstract_logger import StubLogger


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_region_parents.result import GetRegionParentsResult


class TestGetRegionParentsAction:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = TarifficationForReadInMemoryRepo()
        self.action = GetRegionParentsAction(
            repo=self.repo,
            uow=AsyncInMemoryUnitOfWork(),
            logger=StubLogger(),
            config=TarifficationApiApplicationConfig(
                max_nesting_depth=settings.tariffication_dictionaries.max_nesting_depth,
            ),
        )

    @pytest.mark.asyncio
    async def test_execute_query__proper_call__returned_expected(self):
        # arrange
        region_repo_dto_01 = RegionParentRepoDTO(
            id=1,
            name='region_01',
            regions=tuple(),
            is_allowed_for_query=True,
        )
        region_repo_dto_02 = RegionParentRepoDTO(
            id=2,
            name='region_02',
            regions=(region_repo_dto_01,),
            is_allowed_for_query=False,
        )
        region_repo_dto_03 = RegionParentRepoDTO(
            id=3,
            name='region_03',
            regions=(region_repo_dto_02,),
            is_allowed_for_query=True,
        )
        region_repo_dto_04 = RegionParentRepoDTO(
            id=4,
            name='region_04',
            regions=(region_repo_dto_03,),
            is_allowed_for_query=True,
        )
        region_repo_dto_05 = RegionParentRepoDTO(
            id=5,
            name='region_05',
            regions=tuple(),
            is_allowed_for_query=True,
        )
        self.repo.region_parents_dto = RegionParentsRepoOutput(regions=(region_repo_dto_04, region_repo_dto_05))

        query = GetRegionParentsQuery()

        # act
        action_result: GetRegionParentsResult = await self.action.execute_query(query=query)

        # assert
        assert len(action_result.regions) == 2

        assert action_result.regions[0].id == region_repo_dto_04.id
        assert action_result.regions[0].name == region_repo_dto_04.name
        assert action_result.regions[0].is_allowed_for_query is region_repo_dto_04.is_allowed_for_query
        assert len(action_result.regions[0].regions) == 1

        assert action_result.regions[1].id == region_repo_dto_05.id
        assert action_result.regions[1].name == region_repo_dto_05.name
        assert action_result.regions[1].is_allowed_for_query is region_repo_dto_05.is_allowed_for_query
        assert not action_result.regions[1].regions

        level_1_result_dto = action_result.regions[0].regions[0]
        assert level_1_result_dto.id == region_repo_dto_03.id
        assert level_1_result_dto.name == region_repo_dto_03.name
        assert level_1_result_dto.is_allowed_for_query is region_repo_dto_03.is_allowed_for_query
        assert len(level_1_result_dto.regions) == 1

        level_2_result_dto = level_1_result_dto.regions[0]
        assert level_2_result_dto.id == region_repo_dto_02.id
        assert level_2_result_dto.name == region_repo_dto_02.name
        assert level_2_result_dto.is_allowed_for_query is region_repo_dto_02.is_allowed_for_query
        assert len(level_2_result_dto.regions) == 1

        level_3_result_dto = level_2_result_dto.regions[0]
        assert level_3_result_dto.id == region_repo_dto_01.id
        assert level_3_result_dto.name == region_repo_dto_01.name
        assert level_3_result_dto.is_allowed_for_query is region_repo_dto_01.is_allowed_for_query
        assert not level_3_result_dto.regions
