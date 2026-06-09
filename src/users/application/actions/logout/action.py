from src.shared_kernel.application.abstract_action import AbstractCommandAction
from src.users.application.actions.logout.command import LogoutCommand
from src.users.application.actions.logout.result import LogoutResult
from src.users.domain.services.logout.service import LogoutDomainService


class LogoutAction(AbstractCommandAction[LogoutDomainService, None]):
    async def execute_command(self, cmd: LogoutCommand) -> LogoutResult:
        async with self.uow.use_session() as session, self.uow.use_transaction(session=session):
            try:
                domain_result = await self.domain_service.execute(argument=cmd.to_argument())
            except Exception as exc:
                self.logger.error(f'Ошибка отзыва сессии: {exc}')
                raise
            await self.save_events(events=domain_result.events)
            self.logger.info(domain_result.message)
            return LogoutResult(session_id=cmd.session_id)
