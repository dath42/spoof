from __future__ import annotations

from typing import TYPE_CHECKING

from src.api.web.tariffication.application.actions.suggest_direction_costs.result import SuggestDirectionCostsResult
from src.api.web.tariffication.application.repositories.delivery_rates import DeliveryRatesForReadAbstractRepo
from src.shared_kernel.application.abstract_action import AbstractQueryAction


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.suggest_direction_costs.query import SuggestDirectionCostsQuery


class SuggestDirectionCostsAction(AbstractQueryAction[DeliveryRatesForReadAbstractRepo, None]):
    """Экшен для подбора стоимостей по направлению."""

    async def execute_query(self, query: SuggestDirectionCostsQuery) -> SuggestDirectionCostsResult:
        try:
            async with self.uow.use_session():
                repo_output = await self.repo.suggest_direction_costs(repo_input=query.to_repo_input())
        except Exception:
            self.logger.error('При подборе стоимостей по направлению произошла ошибка')
            raise

        return SuggestDirectionCostsResult.from_repo_output(repo_output=repo_output)
