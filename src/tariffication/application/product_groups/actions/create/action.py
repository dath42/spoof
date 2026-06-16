from src.shared_kernel.application.abstract_action import AbstractCommandAction
from src.tariffication.application.product_groups.actions.create.command import CreateProductGroupCommand
from src.tariffication.application.product_groups.actions.create.result import CreateProductGroupResult
from src.tariffication.domain.product_groups.services.create.service import CreateProductGroupDomainService


class CreateProductGroupAction(AbstractCommandAction[CreateProductGroupDomainService, None]):
    """Создание группы товаров"""

    async def execute_command(self, cmd: CreateProductGroupCommand) -> CreateProductGroupResult:
        async with self.uow.use_session() as session, self.uow.use_transaction(session):
            try:
                domain_result = await self.domain_service.execute(argument=cmd.to_argument())
            except Exception as exc:
                self.logger.error(f'При создании группы товаров произошла ошибка: {exc}')
                raise
            await self.save_events(domain_result.events)

        self.logger.info(domain_result.message)
        return CreateProductGroupResult(id=domain_result.data.id)
