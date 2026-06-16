import pytest

from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager
from src.tariffication.adapters.repositories.product_groups_repo import ProductGroupsAlchemyRepo


class TestIsNomenclaturesExistsAlchemyRepo:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = ProductGroupsAlchemyRepo(session_manager=AsyncAlchemySessionManager())

    @pytest.mark.asyncio
    async def test_is_nomenclatures_exists__proper_call__return_true(
        self,
        assert_num_queries,
        db_session_in_active_transaction,
        product_groups_insert_nomenclature,
    ) -> None:
        # arrange
        repo_nomenclature = await product_groups_insert_nomenclature(name='test_nomenclature', ekn='test_ekn')
        repo_nomenclature_2 = await product_groups_insert_nomenclature(name='test_nomenclature_2', ekn='test_ekn_2')
        nomenclature_ids = [repo_nomenclature.id, repo_nomenclature_2.id]
        db_session_in_active_transaction.expire_all()

        # act
        async with assert_num_queries(1):
            result = await self.repo.is_nomenclatures_exists(ids=nomenclature_ids)

        # assert
        assert result.is_exist is True

    @pytest.mark.asyncio
    async def test_is_nomenclatures_exists__proper_call__return_false(
        self,
        assert_num_queries,
        db_session_in_active_transaction,
        product_groups_insert_nomenclature,
    ) -> None:
        # arrange
        repo_nomenclature = await product_groups_insert_nomenclature(name='test_nomenclature', ekn='test_ekn')
        nomenclature_ids = [repo_nomenclature.id, repo_nomenclature.id + 1]
        db_session_in_active_transaction.expire_all()

        # act
        async with assert_num_queries(1):
            result = await self.repo.is_nomenclatures_exists(ids=nomenclature_ids)

        # assert
        assert result.is_exist is False
