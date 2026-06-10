from src.api.web.tariffication.application.actions.get_delivery_rates.query import GetDeliveryRatesQuery
from src.api.web.tariffication.application.actions.get_delivery_rates.result import (
    DeliveryRateResultDTO,
    GetDeliveryRatesResult,
    ResponsiblePersonResultDTO,
)
from src.api.web.tariffication.application.repo_dto.delivery_rates import (
    DeliveryRateRepoOutputDTO,
    GetDeliveryRatesRepoOutput,
)
from src.api.web.tariffication.application.repositories.delivery_rates import DeliveryRatesForReadAbstractRepo
from src.shared_kernel.application.abstract_action import AbstractQueryAction


class GetDeliveryRatesAction(AbstractQueryAction[DeliveryRatesForReadAbstractRepo, None]):
    """Экшен для получения списка тарифов доставки."""

    async def execute_query(self, query: GetDeliveryRatesQuery) -> GetDeliveryRatesResult:
        try:
            async with self.uow.use_session():
                repo_output = await self.repo.get_delivery_rates(repo_input=query.to_repo_input())
        except Exception:
            self.logger.error('При получении списка тарифов доставки возникла ошибка')
            raise

        return self._build_result(repo_output)

    def _build_result(self, repo_output: GetDeliveryRatesRepoOutput) -> GetDeliveryRatesResult:
        return GetDeliveryRatesResult(
            delivery_rates=tuple(self._map_delivery_rate(rate) for rate in repo_output.delivery_rates),
            total_count=repo_output.total_count,
        )

    @staticmethod
    def _map_delivery_rate(repo_rate: DeliveryRateRepoOutputDTO) -> DeliveryRateResultDTO:
        return DeliveryRateResultDTO(
            id=repo_rate.id,
            status=repo_rate.status,
            created_at=repo_rate.created_at,
            transportation_type=repo_rate.transportation_type,
            loading_places=repo_rate.loading_places,
            period_start_at=repo_rate.period_start_at,
            period_end_at=repo_rate.period_end_at,
            currency=repo_rate.currency,
            comment=repo_rate.comment,
            responsible_person=ResponsiblePersonResultDTO(
                id=repo_rate.responsible_person.id,
                full_name=repo_rate.responsible_person.full_name,
                division=repo_rate.responsible_person.division,
            ),
        )
