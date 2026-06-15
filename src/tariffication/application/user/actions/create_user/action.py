from src.shared_kernel.application.abstract_action import AbstractCommandAction
from src.tariffication.application.user.actions.create_user.command import CreateUserCommand
from src.tariffication.domain.user.services.create_user.service import CreateUserDomainService


class CreateUserAction(AbstractCommandAction[CreateUserDomainService, None]):
    async def execute_command(self, cmd: CreateUserCommand):
        async with self.uow.use_session() as session, self.uow.use_transaction(session):
            try:
                result = await self.domain_service.execute(argument=cmd.to_argument())
            except Exception:
                self.logger.error(f'Произошла ошибка при создании пользователя email={cmd.email}')
                raise
            await self.save_events(events=result.events)
        self.logger.info(result.message)
