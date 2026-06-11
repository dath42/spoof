import pytest

from src.api.web.tariffication.adapters.repo import TarifficationForReadInMemoryRepo
from src.api.web.tariffication.application.actions.get_additional_transport_expense.action import (
    GetAdditionalTransportExpenseAction,
)
from src.api.web.tariffication.application.actions.get_additional_transport_expense.query import (
    GetAdditionalTransportExpenseQuery,
)
from src.api.web.tariffication.application.actions.get_additional_transport_expense.result import (
    GetAdditionalTransportExpenseResult,
)
from src.api.web.tariffication.common_enums import VEHICLE_TYPE_DOMAIN_ENUM_TO_SCHEMA_ENUM
from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.application.abstract_logger import StubLogger
from src.shared_kernel.domain.exceptions import NotFoundException


class TestGetAdditionalTransportExpenseAction:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = TarifficationForReadInMemoryRepo()
        self.action = GetAdditionalTransportExpenseAction(
            repo=self.repo,
            uow=AsyncInMemoryUnitOfWork(),
            logger=StubLogger(),
        )

    @pytest.mark.asyncio
    async def test_read__proper_call__return_expected(
        self,
        get_additional_transport_expense_repo_output_factory,
    ):
        # arrange
        repo_expense = get_additional_transport_expense_repo_output_factory()
        self.repo.additional_transport_expenses_details.append(repo_expense)
        query = GetAdditionalTransportExpenseQuery(id=repo_expense.id)

        # act
        action_result: GetAdditionalTransportExpenseResult = await self.action.read(query=query)

        # assert
        assert action_result.id == repo_expense.id
        assert action_result.name == repo_expense.name
        assert action_result.is_delivery_rate is repo_expense.is_delivery_rate
        assert action_result.is_archived is repo_expense.is_archived
        assert action_result.vehicle_type is VEHICLE_TYPE_DOMAIN_ENUM_TO_SCHEMA_ENUM[repo_expense.vehicle_type]
        assert action_result.parent.id == repo_expense.parent.id
        assert action_result.parent.name == repo_expense.parent.name
        assert action_result.nomenclature.id == repo_expense.nomenclature.id
        assert action_result.nomenclature.name == repo_expense.nomenclature.name

    @pytest.mark.asyncio
    async def test_read__expense_not_found__raised_exception(self):
        # arrange
        expense_id = 1
        query = GetAdditionalTransportExpenseQuery(id=expense_id)

        # act
        with pytest.raises(NotFoundException) as exc:
            await self.action.read(query=query)

        # assert
        assert exc.value.code == 'ADDITIONAL_TRANSPORT_EXPENSES_NOT_FOUND'
        assert str(exc.value) == f'Доп расходы по транспорту id={expense_id} не найдены'
