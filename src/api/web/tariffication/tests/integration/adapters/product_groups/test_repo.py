from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
import sqlalchemy as sa

from src.api.web.tariffication.adapters.repositories.product_groups import ProductGroupsForReadAlchemyRepo
from src.api.web.tariffication.application.repo_dto.product_groups import GetProductGroupRepoInput
from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager
from src.shared_kernel.domain.exceptions import NotFoundException
from src.tariffication.adapters.db.models.reference_books import ProductGroup


if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

    from src.api.web.tariffication.application.repo_dto.product_groups import ProductGroupRepoOutput
    from src.tariffication.adapters.db.models.reference_books import Nomenclature, ProductGroupParent


class TestProductGroupsForReadAlchemyRepo:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = ProductGroupsForReadAlchemyRepo(session_manager=AsyncAlchemySessionManager())

    @pytest.mark.asyncio
    async def test_get_product_group_by_id__proper_call__proper_dto_returned(
        self,
        create_product_group_parent,
        create_nomenclature,
        create_product_group,
        assert_num_queries,
    ):
        # arrange
        parent: ProductGroupParent = await create_product_group_parent()
        nomenclature_1: Nomenclature = await create_nomenclature(name='Номенклатура 1', ekn='11111')
        nomenclature_2: Nomenclature = await create_nomenclature(name='Номенклатура 2', ekn='22222')
        product_group: ProductGroup = await create_product_group(
            parent=parent,
            nomenclatures=[nomenclature_1, nomenclature_2],
            is_all_products_required=True,
            is_archived=False,
        )
        dto = GetProductGroupRepoInput(id=product_group.id)
        id_to_nomenclature = {nomenclature.id: nomenclature for nomenclature in (nomenclature_1, nomenclature_2)}

        # act
        async with assert_num_queries(2):
            result_dto: ProductGroupRepoOutput = await self.repo.get_product_group_by_id(dto=dto)

        # assert
        assert result_dto.id == product_group.id
        assert result_dto.name == product_group.name
        assert result_dto.code == str(product_group.id)
        assert result_dto.is_all_products_in_group_required is product_group.is_all_products_required
        assert result_dto.is_archived is product_group.is_archived
        assert result_dto.parent is not None
        assert result_dto.parent.id == parent.id
        assert result_dto.parent.name == parent.name
        assert len(result_dto.nomenclatures) == 2
        for nomenclature_dto in result_dto.nomenclatures:
            expected_nomenclature = id_to_nomenclature[nomenclature_dto.id]
            assert nomenclature_dto.name == expected_nomenclature.name

    @pytest.mark.asyncio
    async def test_get_product_group_by_id__record_not_found__exception_raised(
        self,
        db_session_in_active_transaction: AsyncSession,
        assert_num_queries,
    ):
        # arrange
        await db_session_in_active_transaction.execute(sa.delete(ProductGroup))
        wrong_id = 1

        # act
        async with assert_num_queries(1):
            with pytest.raises(NotFoundException) as exc:
                await self.repo.get_product_group_by_id(dto=GetProductGroupRepoInput(id=wrong_id))

        # assert
        assert exc.value.code is None
        assert str(exc.value) == f'Группа товаров id: {wrong_id} не найдена.'
