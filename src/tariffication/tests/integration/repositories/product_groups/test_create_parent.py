import pytest

from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager
from src.tariffication.adapters.repositories.product_groups_repo import ProductGroupsAlchemyRepo
from src.tariffication.domain.product_groups.repo_dto import CreateProductGroupParentRepoInput


class TestCreateParentAlchemyRepo:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = ProductGroupsAlchemyRepo(session_manager=AsyncAlchemySessionManager())

    @pytest.mark.asyncio
    async def test_create_parent__proper_call__product_group_created(
        self,
        assert_num_queries,
        db_session_in_active_transaction,
        product_groups_insert_parent,
    ) -> None:
        # arrange
        repo_parent = await product_groups_insert_parent(name='test_parent')
        parent_id = repo_parent.id
        repo_dto = CreateProductGroupParentRepoInput(
            name='test_product_group',
            parent_id=parent_id,
            nested_depth=2,
        )
        db_session_in_active_transaction.expire_all()

        # act
        async with assert_num_queries(1):
            result = await self.repo.create_parent(
                dto=repo_dto,
            )

        # assert
        assert result.name == repo_dto.name
        assert result.parent_id == parent_id
        assert result.nested_depth == repo_dto.nested_depth
