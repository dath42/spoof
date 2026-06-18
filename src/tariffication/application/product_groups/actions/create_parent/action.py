from src.shared_kernel.application.abstract_action import AbstractCommandAction
from src.tariffication.application.product_groups.actions.create_parent.command import CreateProductGroupParentCommand
from src.tariffication.application.product_groups.actions.create_parent.config import CreateProductGroupParentConfig
from src.tariffication.application.product_groups.actions.create_parent.result import CreateProductGroupParentResult
from src.tariffication.domain.product_groups.services.create_parent.service import CreateProductGroupParentDomainService


class CreateProductGroupParentAction(
    AbstractCommandAction[CreateProductGroupParentDomainService, CreateProductGroupParentConfig],
):
    """Создание папки для групп товаров"""

    async def execute_command(self, cmd: CreateProductGroupParentCommand) -> CreateProductGroupParentResult:
        async with self.uow.use_session() as session, self.uow.use_transaction(session):
            try:
                domain_result = await self.domain_service.execute(argument=cmd.to_argument(config=self.config))
            except Exception as exc:
                self.logger.error(f'При создании папки для групп товаров произошла ошибка: {exc}')
                raise
            await self.save_events(domain_result.events)

        self.logger.info(domain_result.message)
        return CreateProductGroupParentResult(id=domain_result.data.id)
