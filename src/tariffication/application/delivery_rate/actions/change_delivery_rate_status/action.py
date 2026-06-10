from src.shared_kernel.application.abstract_action import AbstractCommandAction
from src.tariffication.application.delivery_rate.actions.change_delivery_rate_status.command import (
    ChangeDeliveryRateStatusCommand,
)
from src.tariffication.domain.delivery_rate.services.change_status.service import ChangeDeliveryRateStatusDomainService


class ChangeDeliveryRateStatusAction(AbstractCommandAction[ChangeDeliveryRateStatusDomainService, None]):
    """Изменение статуса тарифа доставки"""

    async def execute_command(self, cmd: ChangeDeliveryRateStatusCommand):
        async with self.uow.use_session() as session, self.uow.use_transaction(session):
            try:
                domain_result = await self.domain_service.execute(argument=cmd.to_argument())
            except Exception:
                self.logger.error('При изменении статуса тарифа доставки произошла ошибка')
                raise
            await self.save_events(domain_result.events)

        self.logger.info(domain_result.message)
