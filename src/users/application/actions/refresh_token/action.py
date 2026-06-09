from src.shared_kernel.application.abstract_action import AbstractCommandAction
from src.users.application.actions.refresh_token.command import RefreshTokenCommand
from src.users.application.actions.refresh_token.result import RefreshTokenResult
from src.users.domain.services.refresh_token.service import RefreshTokenDomainService


class RefreshTokenAction(AbstractCommandAction[RefreshTokenDomainService, None]):
    async def execute_command(self, cmd: RefreshTokenCommand) -> RefreshTokenResult:
        async with self.uow.use_session() as session, self.uow.use_transaction(session=session):
            try:
                domain_result = await self.domain_service.execute(argument=cmd.to_argument())
            except Exception as exc:
                self.logger.error(f'Ошибка рефреша токена цифрового профиля: {exc}')
                raise
            await self.save_events(events=domain_result.events)
            self.logger.info(domain_result.message)
            return RefreshTokenResult(
                session_token=domain_result.data.session_token,
                expires_at=domain_result.data.expires_at,
            )
