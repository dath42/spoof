import pytest

from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager
from src.tariffication.adapters.repositories.product_groups_repo import ProductGroupsAlchemyRepo
from src.tariffication.domain.product_groups.repo_dto import CreateProductGroupRepoInput


class TestCreateAlchemyRepo:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = ProductGroupsAlchemyRepo(session_manager=AsyncAlchemySessionManager())

    @pytest.mark.asyncio
    async def test_create__proper_call__product_group_created(
        self,
        assert_num_queries,
        db_session_in_active_transaction,
        product_groups_insert_nomenclature,
        product_groups_insert_parent,
    ) -> None:
        # arrange
        repo_nomenclature = await product_groups_insert_nomenclature(name='test_nomenclature', ekn='test_ekn')
        repo_parent = await product_groups_insert_parent(name='test_parent')
        nomenclature_ids = (repo_nomenclature.id,)
        parent_id = repo_parent.id
        repo_dto = CreateProductGroupRepoInput(
            name='test_product_group',
            is_all_products_in_group_required=False,
            nomenclature_ids=nomenclature_ids,
            parent_id=parent_id,
            is_external=False,
        )
        db_session_in_active_transaction.expire_all()

        # act
        async with assert_num_queries(3):
            result = await self.repo.create(
                dto=repo_dto,
            )

        # assert
        assert result.name == repo_dto.name
        assert result.is_all_products_required == repo_dto.is_all_products_in_group_required
        assert result.nomenclature_ids == nomenclature_ids
        assert result.parent_id == parent_id
        assert result.is_external == repo_dto.is_external
        assert result.is_archived is False
