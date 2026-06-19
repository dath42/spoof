from src.shared_kernel.application.abstract_action import AbstractCommandAction
from src.tariffication.application.additional_transport_expenses.actions.update_parent.command import (
    UpdateAdditionalTransportExpenseParentCommand,
)
from src.tariffication.application.additional_transport_expenses.actions.update_parent.config import (
    UpdateAdditionalTransportExpenseParentConfig,
)
from src.tariffication.domain.additional_transport_expenses.services.update_parent.argument import (
    UpdateAdditionalTransportExpenseParentArgument,
)
from src.tariffication.domain.additional_transport_expenses.services.update_parent.service import (
    UpdateAdditionalTransportExpenseParentDomainService,
)


class UpdateAdditionalTransportExpenseParentAction(
    AbstractCommandAction[
        UpdateAdditionalTransportExpenseParentDomainService,
        UpdateAdditionalTransportExpenseParentConfig,
    ],
):
    """Обновление папки для Доп расходов по транспорту"""

    async def execute_command(self, cmd: UpdateAdditionalTransportExpenseParentCommand):
        domain_argument = UpdateAdditionalTransportExpenseParentArgument(
            id=cmd.id,
            name=cmd.name,
            parent_id=cmd.parent_id,
            max_nested_depth=self.config.max_nesting_depth,
        )

        async with self.uow.use_session() as session, self.uow.use_transaction(session):
            try:
                domain_result = await self.domain_service.execute(argument=domain_argument)
            except Exception:
                self.logger.error('При обновлении папки для Доп расходов по транспорту произошла ошибка')
                raise
            await self.save_events(domain_result.events)

        self.logger.info(domain_result.message)
