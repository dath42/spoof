from src.shared_kernel.application.abstract_action import AbstractCommandAction
from src.tariffication.application.product_groups.actions.update.command import UpdateProductGroupCommand
from src.tariffication.application.product_groups.actions.update.result import UpdateProductGroupResult
from src.tariffication.domain.product_groups.services.update.service import UpdateProductGroupDomainService


class UpdateProductGroupAction(AbstractCommandAction[UpdateProductGroupDomainService, None]):
    """Обновление группы товаров"""

    async def execute_command(self, cmd: UpdateProductGroupCommand) -> UpdateProductGroupResult:
        async with self.uow.use_session() as session, self.uow.use_transaction(session):
            try:
                domain_result = await self.domain_service.execute(argument=cmd.to_argument())
            except Exception as exc:
                self.logger.error(f'При обновлении группы товаров произошла ошибка: {exc}')
                raise
            await self.save_events(domain_result.events)

        self.logger.info(domain_result.message)
        return UpdateProductGroupResult(id=domain_result.data.id)
