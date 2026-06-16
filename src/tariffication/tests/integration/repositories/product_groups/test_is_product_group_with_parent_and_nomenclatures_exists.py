import pytest

from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager
from src.tariffication.adapters.repositories.product_groups_repo import ProductGroupsAlchemyRepo


class TestIsProductGroupWithParentExistsAlchemyRepo:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = ProductGroupsAlchemyRepo(session_manager=AsyncAlchemySessionManager())

    @pytest.mark.asyncio
    async def test_is_product_group_with_parent_and_nomenclatures_exists_exists__proper_call__return_true(
        self,
        assert_num_queries,
        db_session_in_active_transaction,
        product_groups_insert_nomenclature,
        product_groups_insert_parent,
        product_groups_insert_product_group,
    ) -> None:
        # arrange
        repo_nomenclature = await product_groups_insert_nomenclature(name='test_nomenclature', ekn='test_ekn')
        repo_nomenclature_id = repo_nomenclature.id
        repo_parent = await product_groups_insert_parent(name='test_parent')
        parent_id = repo_parent.id
        name = 'test_product_group'

        await product_groups_insert_product_group(name=name, nomenclatures=[repo_nomenclature], parent_id=parent_id)
        db_session_in_active_transaction.expire_all()

        # act
        async with assert_num_queries(2):
            result = await self.repo.is_product_group_with_parent_and_nomenclatures_exists(
                name=name,
                parent_id=parent_id,
                nomenclature_ids={
                    repo_nomenclature_id,
                },
            )

        # assert
        assert result.is_exist is True

    @pytest.mark.asyncio
    async def test_is_product_group_with_parent_exists__proper_call__return_false(
        self,
        assert_num_queries,
        db_session_in_active_transaction,
    ) -> None:
        # arrange
        name = 'test_product_group'
        db_session_in_active_transaction.expire_all()

        # act
        async with assert_num_queries(1):
            result = await self.repo.is_product_group_with_parent_and_nomenclatures_exists(
                name=name,
                parent_id=1,
                nomenclature_ids={1},
            )

        # assert
        assert result.is_exist is False
