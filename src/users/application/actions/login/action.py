from src.shared_kernel.application.abstract_action import AbstractCommandAction
from src.users.application.actions.login.command import LoginCommand
from src.users.application.actions.login.result import LoginResult
from src.users.domain.services.login.service import LoginDomainService


class LoginAction(AbstractCommandAction[LoginDomainService, None]):
    async def execute_command(self, cmd: LoginCommand) -> LoginResult:
        async with self.uow.use_session() as session, self.uow.use_transaction(session=session):
            try:
                domain_result = await self.domain_service.execute(argument=cmd.to_argument())
            except Exception as exc:
                self.logger.error(f'Ошибка авторизации цифрового профиля: {exc}')
                raise
            await self.save_events(events=domain_result.events)
            self.logger.info(domain_result.message)
            return LoginResult(session_token=domain_result.data.session_token, expires_at=domain_result.data.expires_at)
