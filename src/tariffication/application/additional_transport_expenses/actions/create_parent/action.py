from src.shared_kernel.application.abstract_action import AbstractCommandAction
from src.tariffication.application.additional_transport_expenses.actions.create_parent.command import (
    CreateAdditionalTransportExpenseParentCommand,
)
from src.tariffication.application.additional_transport_expenses.actions.create_parent.config import (
    CreateAdditionalTransportExpenseParentConfig,
)
from src.tariffication.application.additional_transport_expenses.actions.create_parent.result import (
    CreateAdditionalTransportExpenseParentResult,
)
from src.tariffication.domain.additional_transport_expenses.services.create_parent.argument import (
    CreateAdditionalTransportExpenseParentArgument,
)
from src.tariffication.domain.additional_transport_expenses.services.create_parent.service import (
    CreateAdditionalTransportExpenseParentDomainService,
)


class CreateAdditionalTransportExpenseParentAction(
    AbstractCommandAction[
        CreateAdditionalTransportExpenseParentDomainService,
        CreateAdditionalTransportExpenseParentConfig,
    ],
):
    """Создание папки для Доп расходов по транспорту"""

    async def execute_command(
        self,
        cmd: CreateAdditionalTransportExpenseParentCommand,
    ) -> CreateAdditionalTransportExpenseParentResult:
        domain_argument = CreateAdditionalTransportExpenseParentArgument(
            name=cmd.name,
            guid=cmd.guid,
            parent_id=cmd.parent_id,
            max_nested_depth=self.config.max_nesting_depth,
        )

        async with self.uow.use_session() as session, self.uow.use_transaction(session):
            try:
                domain_result = await self.domain_service.execute(argument=domain_argument)
            except Exception:
                self.logger.error('При создании папки для Доп расходов по транспорту произошла ошибка')
                raise
            await self.save_events(domain_result.events)

        self.logger.info(domain_result.message)
        return CreateAdditionalTransportExpenseParentResult(id=domain_result.data.id)
