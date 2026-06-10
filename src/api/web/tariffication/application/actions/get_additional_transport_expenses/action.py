from src.api.web.tariffication.application.actions.get_additional_transport_expenses.query import (
    GetAdditionalTransportExpensesQuery,
)
from src.api.web.tariffication.application.actions.get_additional_transport_expenses.result import (
    AdditionalTransportExpenseResultDTO,
    GetAdditionalTransportExpensesResult,
)
from src.api.web.tariffication.application.repo_dto.additional_transport_expenses import (
    GetAdditionalTransportExpensesRepoInput,
    GetAdditionalTransportExpensesRepoOutput,
)
from src.api.web.tariffication.application.repositories.additional_transport_expenses import (
    AdditionalTransportExpensesForReadAbstractRepo,
)
from src.shared_kernel.application.abstract_action import AbstractQueryAction


class GetAdditionalTransportExpensesAction(
    AbstractQueryAction[AdditionalTransportExpensesForReadAbstractRepo, None],
):
    """Экшен для получения списка Доп транспортных расходов"""

    async def execute_query(
        self,
        query: GetAdditionalTransportExpensesQuery,
    ) -> GetAdditionalTransportExpensesResult:
        try:
            repo_input = GetAdditionalTransportExpensesRepoInput(
                search_str=query.search_str,
                parent_id=query.parent_id,
                is_archived=query.is_archived,
                pagination=query.pagination,
                sort_fields=query.sort_fields,
            )
            async with self.uow.use_session():
                repo_output = await self.repo.get_additional_transport_expenses(input=repo_input)
        except Exception:
            self.logger.error('При получении списка Доп транспортных расходов возникла ошибка')
            raise

        return self._build_result(repo_output)

    def _build_result(
        self,
        repo_output: GetAdditionalTransportExpensesRepoOutput,
    ) -> GetAdditionalTransportExpensesResult:
        return GetAdditionalTransportExpensesResult(
            total_count=repo_output.total_count,
            additional_transport_expenses=tuple(
                AdditionalTransportExpenseResultDTO(
                    id=repo_expense.id,
                    name=repo_expense.name,
                    code=repo_expense.code,
                    is_delivery_rate=repo_expense.is_delivery_rate,
                )
                for repo_expense in repo_output.additional_transport_expenses
            ),
        )
