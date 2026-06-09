from src.api.web.tariffication.application.actions.get_additional_transport_expenses_parents.query import (
    GetAdditionalTransportExpensesParentsQuery,
)
from src.api.web.tariffication.application.actions.get_additional_transport_expenses_parents.result import (
    AdditionalTransportExpensesParentResultDTO,
    GetAdditionalTransportExpensesParentsResult,
)
from src.api.web.tariffication.application.repo_dto.additional_transport_expenses import (
    AdditionalTransportExpensesParentRepoDTO,
    GetAdditionalTransportExpensesParentsRepoOutput,
)
from src.api.web.tariffication.application.repositories.additional_transport_expenses import (
    AdditionalTransportExpensesForReadAbstractRepo,
)
from src.shared_kernel.application.abstract_action import AbstractQueryAction


class GetAdditionalTransportExpensesParentsAction(
    AbstractQueryAction[AdditionalTransportExpensesForReadAbstractRepo, None],
):
    """Экшен для получения структуры папок справочника Доп транспортных расходов"""

    async def execute_query(
        self,
        query: GetAdditionalTransportExpensesParentsQuery,
    ) -> GetAdditionalTransportExpensesParentsResult:
        try:
            async with self.uow.use_session():
                repo_output = await self.repo.get_additional_transport_expenses_parents()
        except Exception:
            self.logger.error('При получении структуры папок справочника Доп транспортных расходов возникла ошибка')
            raise

        return self._build_result(repo_output)

    def _build_result(
        self,
        repo_output: GetAdditionalTransportExpensesParentsRepoOutput,
    ) -> GetAdditionalTransportExpensesParentsResult:
        return GetAdditionalTransportExpensesParentsResult(
            parents=tuple(
                AdditionalTransportExpensesParentResultDTO(
                    id=repo_parent_output.id,
                    name=repo_parent_output.name,
                    children=self._get_children(repo_parent_output),
                )
                for repo_parent_output in repo_output.parents
            ),
        )

    def _get_children(
        self,
        repo_parent_output: AdditionalTransportExpensesParentRepoDTO,
    ) -> tuple[AdditionalTransportExpensesParentResultDTO, ...]:
        return tuple(
            AdditionalTransportExpensesParentResultDTO(
                id=repo_child.id,
                name=repo_child.name,
                children=self._get_children(repo_child),
            )
            for repo_child in repo_parent_output.children
        )
