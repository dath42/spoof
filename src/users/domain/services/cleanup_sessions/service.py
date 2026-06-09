from src.shared_kernel.domain.services import AbstractDomainService
from src.users.application.repo.dto import GetSessionRepoOutput
from src.users.domain.events.session_cleaned_up import SessionCleanedUpDomainEvent
from src.users.domain.repo import UsersAbstractRepo
from src.users.domain.services.cleanup_sessions.argument import CleanupSessionsArgument
from src.users.domain.services.cleanup_sessions.result import CleanupSessionsDomainResult


class CleanupSessionsDomainService(AbstractDomainService[UsersAbstractRepo]):
    async def execute(self, argument: CleanupSessionsArgument) -> CleanupSessionsDomainResult:
        cleaned_sessions = await self.repo.cleanup_sessions()
        expired_sessions = await self.repo.expire_sessions()
        return CleanupSessionsDomainResult(
            events=[SessionCleanedUpDomainEvent(session_id=session.session_id) for session in cleaned_sessions],
            message=(
                f'Успешно удалены устаревшие сессии: {self._get_sessions_log_str(sessions=cleaned_sessions)}. '
                f'Истекло время жизни сессий: {self._get_sessions_log_str(sessions=expired_sessions)}.'
            ),
        )

    def _get_sessions_log_str(self, sessions: list[GetSessionRepoOutput]) -> str:
        return f'{[self._get_session_log_str(session) for session in sessions]}'

    def _get_session_log_str(self, session: GetSessionRepoOutput) -> str:
        return (
            f'session_id: {session.session_id}, user_id: {session.user_id}, '
            f'email: {session.email}, full_name: {session.full_name}'
        )
