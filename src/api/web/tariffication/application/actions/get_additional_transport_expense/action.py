from __future__ import annotations

from typing import TYPE_CHECKING

from src.api.web.tariffication.application.actions.get_additional_transport_expense.result import (
    GetAdditionalTransportExpenseResult,
)
from src.api.web.tariffication.application.repositories.additional_transport_expenses import (
    AdditionalTransportExpensesForReadAbstractRepo,
)
from src.shared_kernel.application.abstract_action import AbstractQueryAction


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_additional_transport_expense.query import (
        GetAdditionalTransportExpenseQuery,
    )


class GetAdditionalTransportExpenseAction(
    AbstractQueryAction[AdditionalTransportExpensesForReadAbstractRepo, None],
):
    """Экшен для получения детальной информации по Доп расходам на транспорт"""

    async def execute_query(
        self,
        query: GetAdditionalTransportExpenseQuery,
    ) -> GetAdditionalTransportExpenseResult:
        try:
            async with self.uow.use_session():
                repo_output = await self.repo.get_additional_transport_expense(
                    input=query.to_repo_dto(),
                )
        except Exception:
            self.logger.error('При получении детальной информации по Доп расходам на транспорт возникла ошибка')
            raise

        return GetAdditionalTransportExpenseResult.from_repo_dto(dto=repo_output)
