from src.shared_kernel.domain.services import AbstractDomainService
from src.users.domain.events.user_logged_out import UserLoggedOutDomainEvent
from src.users.domain.repo import UsersAbstractRepo
from src.users.domain.services.logout.argument import LogoutArgument
from src.users.domain.services.logout.result import LogoutDomainResult, LogoutDomainResultDTO


class LogoutDomainService(AbstractDomainService[UsersAbstractRepo]):
    async def execute(self, argument: LogoutArgument) -> LogoutDomainResult:
        await self.repo.revoke_session(session_id=argument.session_id)
        return LogoutDomainResult(
            data=LogoutDomainResultDTO(session_id=argument.session_id),
            events=[UserLoggedOutDomainEvent(user_id=argument.user_id, session_id=argument.session_id)],
            message=f'Пользователь {argument.user_id} успешно отозвал сессию {argument.session_id}',
        )
