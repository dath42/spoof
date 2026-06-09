from src.shared_kernel.application.abstract_action import AbstractCommandAction
from src.tariffication.application.delivery_rate.actions.update_delivery_rate.command import UpdateDeliveryRateCommand
from src.tariffication.application.delivery_rate.rules import DirectionsCostExclusivePlace
from src.tariffication.domain.delivery_rate.services.update_delivery_rate.service import UpdateDeliveryRateDomainService


class UpdateDeliveryRateAction(AbstractCommandAction[UpdateDeliveryRateDomainService, None]):
    """Обновление тарифа доставки"""

    async def execute_command(self, cmd: UpdateDeliveryRateCommand):
        await self.check_rule(rule=DirectionsCostExclusivePlace(cmd=cmd))

        async with self.uow.use_session() as session, self.uow.use_transaction(session):
            try:
                domain_result = await self.domain_service.execute(argument=cmd.to_argument())
            except Exception:
                self.logger.error('При обновлении тарифа доставки произошла ошибка')
                raise
            await self.save_events(domain_result.events)

        self.logger.info(domain_result.message)
