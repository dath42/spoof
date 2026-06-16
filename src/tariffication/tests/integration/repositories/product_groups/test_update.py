import pytest

from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager
from src.tariffication.adapters.repositories.product_groups_repo import ProductGroupsAlchemyRepo
from src.tariffication.domain.product_groups.repo_dto import UpdateProductGroupRepoInput


class TestUpdateAlchemyRepo:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = ProductGroupsAlchemyRepo(session_manager=AsyncAlchemySessionManager())

    @pytest.mark.asyncio
    async def test_update__proper_call__return_dto(
        self,
        assert_num_queries,
        db_session_in_active_transaction,
        product_groups_insert_nomenclature,
        product_groups_insert_parent,
        product_groups_insert_product_group,
    ) -> None:
        # arrange
        repo_nomenclature = await product_groups_insert_nomenclature(name='test_nomenclature', ekn='test_ekn')
        repo_nomenclature_2 = await product_groups_insert_nomenclature(name='test_nomenclature_2', ekn='test_ekn_2')
        repo_parent = await product_groups_insert_parent(name='test_parent')
        repo_parent_2 = await product_groups_insert_parent(name='test_parent_2')
        parent_id = repo_parent.id
        parent_2_id = repo_parent_2.id
        repo_nomenclature_2_id = repo_nomenclature_2.id
        repo_product_group = await product_groups_insert_product_group(
            name='test_product_group',
            nomenclatures=[repo_nomenclature],
            parent_id=parent_id,
        )
        product_group_id = repo_product_group.id
        db_session_in_active_transaction.expire_all()
        dto = UpdateProductGroupRepoInput(
            id=product_group_id,
            name='ANOTHER NAME',
            is_all_products_required=False,
            parent_id=parent_2_id,
            is_archived=True,
            nomenclature_ids=[repo_nomenclature_2_id],
        )

        # act
        async with assert_num_queries(4):
            result = await self.repo.update(dto=dto)

        # assert
        assert result.id == product_group_id
        assert result.parent_id == dto.parent_id
        assert result.name == dto.name
        assert result.is_all_products_required == dto.is_all_products_required
        assert result.is_archived == dto.is_archived
        assert result.nomenclature_ids == dto.nomenclature_ids
