from src.shared_kernel.application.abstract_action import AbstractCommandAction
from src.users.application.actions.create_superuser.command import CreateSuperuserCommand
from src.users.application.actions.create_superuser.config import CreateSuperuserConfig
from src.users.domain.services.create_superuser.service import CreateSuperuserDomainService


class CreateSuperuserAction(AbstractCommandAction[CreateSuperuserDomainService, CreateSuperuserConfig]):
    async def execute_command(self, cmd: CreateSuperuserCommand) -> None:
        async with self.uow.use_session() as session, self.uow.use_transaction(session=session):
            try:
                domain_result = await self.domain_service.execute(argument=cmd.to_argument(config=self.config))
            except Exception as exc:
                self.logger.error(f'Ошибка создания администратора, {exc}')
                raise
            await self.save_events(events=domain_result.events)
            self.logger.info(domain_result.message)
