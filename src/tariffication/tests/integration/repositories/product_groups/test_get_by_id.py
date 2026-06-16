import pytest

from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager
from src.tariffication.adapters.repositories.product_groups_repo import ProductGroupsAlchemyRepo
from src.tariffication.domain.exceptions import ProductGroupNotFoundException


class TestGetByIdAlchemyRepo:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = ProductGroupsAlchemyRepo(session_manager=AsyncAlchemySessionManager())

    @pytest.mark.asyncio
    async def test_get_by_id__proper_call__return_dto(
        self,
        assert_num_queries,
        db_session_in_active_transaction,
        product_groups_insert_nomenclature,
        product_groups_insert_parent,
        product_groups_insert_product_group,
    ) -> None:
        # arrange
        repo_nomenclature = await product_groups_insert_nomenclature(name='test_nomenclature', ekn='test_ekn')
        repo_parent = await product_groups_insert_parent(name='test_parent')
        parent_id = repo_parent.id
        name = 'test_product_group'

        repo_product_group = await product_groups_insert_product_group(
            name=name,
            nomenclatures=[repo_nomenclature],
            parent_id=parent_id,
        )
        product_group_id = repo_product_group.id
        db_session_in_active_transaction.expire_all()

        # act
        async with assert_num_queries(2):
            result = await self.repo.get_by_id(product_group_id=product_group_id)

        # assert
        assert result.id == product_group_id
        assert result.parent_id == parent_id
        assert result.name == name

    @pytest.mark.asyncio
    async def test_get_by_id__product_group_not_exists__raise_exception(
        self,
        assert_num_queries,
        db_session_in_active_transaction,
    ) -> None:
        # arrange
        product_group_id = 1

        # act
        with pytest.raises(ProductGroupNotFoundException) as exc_info:
            await self.repo.get_by_id(product_group_id=product_group_id)

        # assert
        assert str(exc_info.value) == (f'Группа товаров id={product_group_id} не найдена')
