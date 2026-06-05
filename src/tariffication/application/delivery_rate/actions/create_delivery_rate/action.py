from src.shared_kernel.application.abstract_action import AbstractCommandAction
from src.tariffication.application.delivery_rate.actions.create_delivery_rate.command import CreateDeliveryRateCommand
from src.tariffication.application.delivery_rate.actions.create_delivery_rate.result import CreateDeliveryRateResult
from src.tariffication.application.delivery_rate.rules import DirectionsCostExclusivePlace
from src.tariffication.domain.delivery_rate.services.create_delivery_rate.service import CreateDeliveryRateDomainService


class CreateDeliveryRateAction(AbstractCommandAction[CreateDeliveryRateDomainService, None]):
    """Создание тарифа доставки"""

    async def execute_command(self, cmd: CreateDeliveryRateCommand) -> CreateDeliveryRateResult:
        await self.check_rule(rule=DirectionsCostExclusivePlace(cmd=cmd))

        async with self.uow.use_session() as session, self.uow.use_transaction(session):
            try:
                domain_result = await self.domain_service.execute(argument=cmd.to_argument())
            except Exception:
                self.logger.error('При создании тарифа доставки произошла ошибка')
                raise
            await self.save_events(domain_result.events)

        self.logger.info(domain_result.message)
        return CreateDeliveryRateResult(id=domain_result.data.id)
