from src.shared_kernel.application.abstract_action import AbstractCommandAction
from src.tariffication.application.delivery_rate.actions.expire_delivery_rates.command import ExpireDeliveryRatesCommand
from src.tariffication.domain.delivery_rate.services.expire_delivery_rates.service import (
    ExpireDeliveryRatesDomainService,
)


class ExpireDeliveryRatesAction(AbstractCommandAction[ExpireDeliveryRatesDomainService, None]):
    async def execute_command(self, cmd: ExpireDeliveryRatesCommand):
        async with self.uow.use_session() as session, self.uow.use_transaction(session):
            try:
                domain_result = await self.domain_service.execute(argument=cmd.to_argument())
            except Exception:
                self.logger.error('Произошла ошибка при переводе тарифов доставки в истекшие')
                raise
            await self.save_events(domain_result.events)
        self.logger.info(domain_result.message)
