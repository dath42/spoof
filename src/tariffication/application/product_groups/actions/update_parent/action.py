from src.shared_kernel.application.abstract_action import AbstractCommandAction
from src.tariffication.application.product_groups.actions.update_parent.command import UpdateProductGroupParentCommand
from src.tariffication.application.product_groups.actions.update_parent.config import UpdateProductGroupParentConfig
from src.tariffication.application.product_groups.actions.update_parent.result import UpdateProductGroupParentResult
from src.tariffication.domain.product_groups.services.update_parent.service import UpdateProductGroupParentDomainService


class UpdateProductGroupParentAction(
    AbstractCommandAction[UpdateProductGroupParentDomainService, UpdateProductGroupParentConfig],
):
    """Обновление папки для групп товаров"""

    async def execute_command(self, cmd: UpdateProductGroupParentCommand) -> UpdateProductGroupParentResult:
        async with self.uow.use_session() as session, self.uow.use_transaction(session):
            try:
                domain_result = await self.domain_service.execute(argument=cmd.to_argument(config=self.config))
            except Exception as exc:
                self.logger.error(f'При обновлении папки для групп товаров произошла ошибка: {exc}')
                raise
            await self.save_events(domain_result.events)

        self.logger.info(domain_result.message)
        return UpdateProductGroupParentResult(id=domain_result.data.id)
