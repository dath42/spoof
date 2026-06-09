from src.shared_kernel.application.abstract_action import AbstractCommandAction
from src.users.application.actions.cleanup_sessions.command import CleanupSessionsCommand
from src.users.domain.services.cleanup_sessions.service import CleanupSessionsDomainService


class CleanupSessionsAction(AbstractCommandAction[CleanupSessionsDomainService, None]):
    async def execute_command(self, cmd: CleanupSessionsCommand) -> None:
        async with self.uow.use_session() as session, self.uow.use_transaction(session=session):
            try:
                domain_result = await self.domain_service.execute(argument=cmd.to_argument())
            except Exception as exc:
                self.logger.error(
                    f'Ошибка удаления устаревших сессий, {exc}',
                )
                raise
            await self.save_events(events=domain_result.events)
            self.logger.info(domain_result.message)
