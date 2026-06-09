from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from src.api.web.tariffication.adapters.repo import TarifficationForReadInMemoryRepo
from src.api.web.tariffication.application.actions.get_product_group_parents.action import GetProductGroupParentsAction
from src.api.web.tariffication.application.actions.get_product_group_parents.query import GetProductGroupParentsQuery
from src.api.web.tariffication.application.config import TarifficationApiApplicationConfig
from src.api.web.tariffication.application.repo_dto.product_groups import (
    ProductGroupParentDTO,
    ProductGroupParentsRepoOutput,
)
from src.config import settings
from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.application.abstract_logger import StubLogger


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_product_group_parents.result import (
        GetProductGroupParentsResult,
    )


class TestGetProductGroupParentsAction:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = TarifficationForReadInMemoryRepo()
        self.action = GetProductGroupParentsAction(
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
        parent_repo_dto_01 = ProductGroupParentDTO(id=1, name='parent_01', children=tuple())
        parent_repo_dto_02 = ProductGroupParentDTO(id=2, name='parent_02', children=(parent_repo_dto_01,))
        parent_repo_dto_03 = ProductGroupParentDTO(id=3, name='parent_03', children=(parent_repo_dto_02,))
        parent_repo_dto_04 = ProductGroupParentDTO(id=4, name='parent_04', children=(parent_repo_dto_03,))
        parent_repo_dto_05 = ProductGroupParentDTO(id=5, name='parent_05', children=tuple())

        self.repo.product_group_parents_dto = ProductGroupParentsRepoOutput(
            parents=(parent_repo_dto_04, parent_repo_dto_05),
        )
        query = GetProductGroupParentsQuery()

        # act
        action_result: GetProductGroupParentsResult = await self.action.execute_query(query=query)

        # assert
        assert len(action_result.parents) == 2

        assert action_result.parents[0].id == parent_repo_dto_04.id
        assert action_result.parents[0].name == parent_repo_dto_04.name
        assert len(action_result.parents[0].children) == 1

        assert action_result.parents[1].id == parent_repo_dto_05.id
        assert action_result.parents[1].name == parent_repo_dto_05.name
        assert not action_result.parents[1].children

        level_1_result_dto = action_result.parents[0].children[0]
        assert level_1_result_dto.id == parent_repo_dto_03.id
        assert level_1_result_dto.name == parent_repo_dto_03.name
        assert len(level_1_result_dto.children) == 1

        level_2_result_dto = level_1_result_dto.children[0]
        assert level_2_result_dto.id == parent_repo_dto_02.id
        assert level_2_result_dto.name == parent_repo_dto_02.name
        assert len(level_2_result_dto.children) == 1

        level_3_result_dto = level_2_result_dto.children[0]
        assert level_3_result_dto.id == parent_repo_dto_01.id
        assert level_3_result_dto.name == parent_repo_dto_01.name
        assert not level_3_result_dto.children
