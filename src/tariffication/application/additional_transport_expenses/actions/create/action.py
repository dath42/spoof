from src.shared_kernel.application.abstract_action import AbstractCommandAction
from src.tariffication.application.additional_transport_expenses.actions.create.command import (
    CreateAdditionalTransportExpenseCommand,
)
from src.tariffication.application.additional_transport_expenses.actions.create.result import (
    CreateAdditionalTransportExpenseResult,
)
from src.tariffication.domain.additional_transport_expenses.services.create.service import (
    CreateAdditionalTransportExpenseDomainService,
)


class CreateAdditionalTransportExpenseAction(
    AbstractCommandAction[CreateAdditionalTransportExpenseDomainService, None],
):
    """Создание Доп расхода по транспорту"""

    async def execute_command(
        self,
        cmd: CreateAdditionalTransportExpenseCommand,
    ) -> CreateAdditionalTransportExpenseResult:
        async with self.uow.use_session() as session, self.uow.use_transaction(session):
            try:
                domain_result = await self.domain_service.execute(argument=cmd.to_argument())
            except Exception:
                self.logger.error('При создании Доп расхода по транспорту произошла ошибка')
                raise
            await self.save_events(domain_result.events)

        self.logger.info(domain_result.message)
        return CreateAdditionalTransportExpenseResult(id=domain_result.data.id)
