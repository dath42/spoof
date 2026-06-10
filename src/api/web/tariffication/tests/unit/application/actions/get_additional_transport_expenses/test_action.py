import pytest

from src.api.web.tariffication.adapters.repo import TarifficationForReadInMemoryRepo
from src.api.web.tariffication.application.actions.get_additional_transport_expenses.action import (
    GetAdditionalTransportExpensesAction,
)
from src.api.web.tariffication.application.actions.get_additional_transport_expenses.query import (
    GetAdditionalTransportExpensesQuery,
)
from src.api.web.tariffication.application.actions.get_additional_transport_expenses.result import (
    GetAdditionalTransportExpensesResult,
)
from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.application.abstract_logger import StubLogger
from src.shared_kernel.application.pagination import PageSizePagination


class TestGetAdditionalTransportExpensesAction:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = TarifficationForReadInMemoryRepo()
        self.action = GetAdditionalTransportExpensesAction(
            repo=self.repo,
            uow=AsyncInMemoryUnitOfWork(),
            logger=StubLogger(),
        )

    @pytest.mark.asyncio
    async def test_read__proper_call_no_additional_transport_expenses__return_empty(self):
        # arrange
        query = GetAdditionalTransportExpensesQuery(
            parent_id=1,
            search_str=None,
            is_archived=None,
            pagination=PageSizePagination(page=1, size=10),
            sort_fields=None,
        )

        # act
        action_result: GetAdditionalTransportExpensesResult = await self.action.read(query=query)

        # assert
        assert not action_result.additional_transport_expenses
        assert action_result.total_count == 0

    @pytest.mark.asyncio
    async def test_read__proper_call__return_expected(
        self,
        additional_transport_expense_repo_dto_factory,
    ):
        # arrange
        repo_expenses = sorted(
            [
                additional_transport_expense_repo_dto_factory(name='expense_1'),
                additional_transport_expense_repo_dto_factory(name='expense_2'),
                additional_transport_expense_repo_dto_factory(name='expense_3'),
            ],
            key=lambda expense: expense.id,
        )
        self.repo.additional_transport_expenses_by_parent[1] = repo_expenses

        query = GetAdditionalTransportExpensesQuery(
            parent_id=1,
            search_str=None,
            is_archived=None,
            pagination=PageSizePagination(page=1, size=10),
            sort_fields=None,
        )

        # act
        action_result: GetAdditionalTransportExpensesResult = await self.action.read(query=query)
        result_expenses = sorted(action_result.additional_transport_expenses, key=lambda expense: expense.id)

        # assert
        assert len(action_result.additional_transport_expenses) == 3
        assert action_result.total_count == 3

        for repo_expense, res_expense in zip(repo_expenses, result_expenses, strict=True):
            assert res_expense.id == repo_expense.id
            assert res_expense.name == repo_expense.name
            assert res_expense.is_delivery_rate == repo_expense.is_delivery_rate
