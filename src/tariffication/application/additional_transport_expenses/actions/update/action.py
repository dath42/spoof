from src.shared_kernel.application.abstract_action import AbstractCommandAction
from src.tariffication.application.additional_transport_expenses.actions.update.command import (
    UpdateAdditionalTransportExpenseCommand,
)
from src.tariffication.domain.additional_transport_expenses.services.update.service import (
    UpdateAdditionalTransportExpenseDomainService,
)


class UpdateAdditionalTransportExpenseAction(
    AbstractCommandAction[UpdateAdditionalTransportExpenseDomainService, None],
):
    """Обновление Доп расхода по транспорту"""

    async def execute_command(self, cmd: UpdateAdditionalTransportExpenseCommand) -> None:
        async with self.uow.use_session() as session, self.uow.use_transaction(session):
            try:
                domain_result = await self.domain_service.execute(argument=cmd.to_argument())
            except Exception:
                self.logger.error('При обновлении Доп расхода по транспорту произошла ошибка')
                raise
            await self.save_events(domain_result.events)

        self.logger.info(domain_result.message)
