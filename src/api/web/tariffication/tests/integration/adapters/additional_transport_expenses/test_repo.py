import pytest

from src.api.web.tariffication.adapters.repositories.additional_transport_expenses import (
    AdditionalTransportExpensesForReadAlchemyRepo,
)
from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager


class TestAdditionalTransportExpensesForReadAlchemyRepo:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = AdditionalTransportExpensesForReadAlchemyRepo(
            session_manager=AsyncAlchemySessionManager(),
        )

    @pytest.mark.asyncio
    async def test_get_additional_transport_expenses_parents__proper_call_no_parents__return_empty(self, db_session):
        # act
        repo_result = await self.repo.get_additional_transport_expenses_parents()

        # assert
        assert not repo_result.parents

    @pytest.mark.asyncio
    async def test_get_additional_transport_expenses_parents__proper_call_only_top_level_exist__return_expected(
        self,
        create_additional_transport_expense_parent,
        db_session,
    ):
        # arrange
        top_parent_1 = await create_additional_transport_expense_parent(
            name='Топ Папка 1',
            nested_depth=1,
            parent_id=None,
        )
        top_parent_2 = await create_additional_transport_expense_parent(
            name='Топ Папка 2',
            nested_depth=1,
            parent_id=None,
        )

        # act
        repo_result = await self.repo.get_additional_transport_expenses_parents()
        id_to_top_parent = {parent.id: parent for parent in repo_result.parents}

        # assert
        assert len(repo_result.parents) == 2
        assert set(id_to_top_parent.keys()) == {top_parent_1.id, top_parent_2.id}

        res_parent_1 = id_to_top_parent[top_parent_1.id]
        assert not res_parent_1.children

        res_parent_2 = id_to_top_parent[top_parent_2.id]
        assert not res_parent_2.children

    @pytest.mark.asyncio
    async def test_get_additional_transport_expenses_parents__proper_call_three_levels_exist__return_expected(
        self,
        create_additional_transport_expense_parent,
        db_session,
    ):
        # arrange
        top_parent_1 = await create_additional_transport_expense_parent(
            name='Топ Папка 1',
            nested_depth=1,
            parent_id=None,
        )
        top_parent_2 = await create_additional_transport_expense_parent(
            name='Топ Папка 2',
            nested_depth=1,
            parent_id=None,
        )
        child_1 = await create_additional_transport_expense_parent(
            name='Дочерняя Папка 1',
            nested_depth=2,
            parent_id=top_parent_1.id,
        )
        child_2 = await create_additional_transport_expense_parent(
            name='Дочерняя Папка 2',
            nested_depth=3,
            parent_id=child_1.id,
        )

        # act
        repo_result = await self.repo.get_additional_transport_expenses_parents()
        id_to_top_parent = {parent.id: parent for parent in repo_result.parents}

        # assert
        assert len(repo_result.parents) == 2
        assert set(id_to_top_parent.keys()) == {top_parent_1.id, top_parent_2.id}

        res_parent_1 = id_to_top_parent[top_parent_1.id]
        assert len(res_parent_1.children) == 1

        res_child_1 = res_parent_1.children[0]
        assert res_child_1.id == child_1.id
        assert len(res_child_1.children) == 1

        res_child_2 = res_child_1.children[0]
        assert res_child_2.id == child_2.id
        assert not res_child_2.children

        res_parent_2 = id_to_top_parent[top_parent_2.id]
        assert not res_parent_2.children
