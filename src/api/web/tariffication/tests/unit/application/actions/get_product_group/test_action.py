from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from src.api.web.tariffication.adapters.repositories.product_groups import ProductGroupsForReadInMemoryRepo
from src.api.web.tariffication.application.actions.get_product_group.action import GetProductGroupAction
from src.api.web.tariffication.application.actions.get_product_group.query import GetProductGroupQuery
from src.api.web.tariffication.application.repo_dto.product_groups import (
    ProductGroupNomenclatureRepoDTO,
    ProductGroupParentRepoDTO,
    ProductGroupRepoOutput,
)
from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.application.abstract_logger import StubLogger
from src.shared_kernel.domain.exceptions import NotFoundException


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_product_group.result import GetProductGroupResult


class TestGetProductGroupAction:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = ProductGroupsForReadInMemoryRepo()
        self.action = GetProductGroupAction(
            repo=self.repo,
            uow=AsyncInMemoryUnitOfWork(),
            logger=StubLogger(),
        )

    @pytest.mark.asyncio
    async def test_execute_query__proper_call__returned_expected(self):
        # arrange
        product_group_id = 1
        existing_record = ProductGroupRepoOutput(
            id=product_group_id,
            name='name',
            code='1',
            is_all_products_in_group_required=True,
            is_archived=False,
            parent=ProductGroupParentRepoDTO(id=22, name='parent'),
            nomenclatures=[
                ProductGroupNomenclatureRepoDTO(id=101, name='nomenclature 1'),
                ProductGroupNomenclatureRepoDTO(id=102, name='nomenclature 2'),
            ],
        )
        self.repo.product_group_repo_output_dto = existing_record
        query = GetProductGroupQuery(id=product_group_id)

        # act
        action_result: GetProductGroupResult = await self.action.execute_query(query=query)

        # assert
        assert action_result.id == product_group_id
        assert action_result.name == existing_record.name
        assert action_result.code == existing_record.code
        assert action_result.is_all_products_in_group_required == existing_record.is_all_products_in_group_required
        assert action_result.is_archived == existing_record.is_archived

        assert action_result.parent is not None
        assert existing_record.parent is not None
        assert action_result.parent.id == existing_record.parent.id
        assert action_result.parent.name == existing_record.parent.name

        assert len(action_result.nomenclatures) == 2
        assert action_result.nomenclatures[0].id == existing_record.nomenclatures[0].id
        assert action_result.nomenclatures[0].name == existing_record.nomenclatures[0].name
        assert action_result.nomenclatures[1].id == existing_record.nomenclatures[1].id
        assert action_result.nomenclatures[1].name == existing_record.nomenclatures[1].name

    @pytest.mark.asyncio
    async def test_execute_query__object_not_exists__raised_exception(self):
        # arrange
        self.repo.product_group_repo_output_dto = None
        product_group_id = 1
        query = GetProductGroupQuery(id=product_group_id)

        # act
        with pytest.raises(NotFoundException) as exc:
            await self.action.execute_query(query=query)

        # assert
        assert exc.value.code is None
        assert str(exc.value) == f'Группа товаров id: {product_group_id} не найдена.'
