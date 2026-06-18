import pytest

from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager
from src.tariffication.adapters.repositories.product_groups_repo import ProductGroupsAlchemyRepo
from src.tariffication.domain.product_groups.repo_dto import UpdateProductGroupParentRepoInput


class TestUpdateParentAlchemyRepo:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = ProductGroupsAlchemyRepo(session_manager=AsyncAlchemySessionManager())

    @pytest.mark.asyncio
    async def test_update_parent__proper_call__product_group_created(
        self,
        assert_num_queries,
        db_session_in_active_transaction,
        product_groups_insert_parent,
    ) -> None:
        # arrange
        repo_parent = await product_groups_insert_parent(name='test_parent')
        repo_parent_2 = await product_groups_insert_parent(name='new_parent')

        parent_id = repo_parent.id
        new_parent_id = repo_parent_2.id
        repo_dto = UpdateProductGroupParentRepoInput(
            id=parent_id,
            name='test_product_group',
            parent_id=new_parent_id,
            nested_depth=1,
        )
        db_session_in_active_transaction.expire_all()

        # act
        async with assert_num_queries(2):
            result = await self.repo.update_parent(dto=repo_dto)

        # assert
        assert result.name == repo_dto.name
        assert result.parent_id == repo_dto.parent_id
        assert result.nested_depth == repo_dto.nested_depth
