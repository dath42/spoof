from __future__ import annotations

from typing import TYPE_CHECKING

from src.api.web.tariffication.application.actions.get_delivery_rate.result import GetDeliveryRateResult
from src.api.web.tariffication.application.repositories.delivery_rates import DeliveryRatesForReadAbstractRepo
from src.shared_kernel.application.abstract_action import AbstractQueryAction


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_delivery_rate.query import GetDeliveryRateQuery


class GetDeliveryRateAction(AbstractQueryAction[DeliveryRatesForReadAbstractRepo, None]):
    """Экшен для получения детальной информации по тарифу доставки."""

    async def execute_query(self, query: GetDeliveryRateQuery) -> GetDeliveryRateResult:
        try:
            async with self.uow.use_session():
                repo_output = await self.repo.get_delivery_rate(repo_input=query.to_repo_input())
        except Exception:
            self.logger.error('При получении детальной информации по тарифу доставки произошла ошибка')
            raise

        return GetDeliveryRateResult.from_repo_output(repo_output=repo_output)
