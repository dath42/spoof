from src.shared_kernel.domain.services import AbstractDomainService
from src.users.application.repo.dto import LoginRepoInput
from src.users.domain.events.user_token_refreshed import UserTokenRefreshedDomainEvent
from src.users.domain.repo import DigitalProfileAbstractRepo, UsersAbstractRepo
from src.users.domain.services.refresh_token.argument import RefreshTokenArgument
from src.users.domain.services.refresh_token.result import RefreshTokenDomainResult, RefreshTokenDomainResultDTO


class RefreshTokenDomainService(AbstractDomainService[UsersAbstractRepo]):
    def __init__(
        self,
        digital_profile_repo: DigitalProfileAbstractRepo,
        repo: UsersAbstractRepo,
    ) -> None:
        self.digital_profile_repo = digital_profile_repo
        super().__init__(repo=repo)

    async def execute(self, argument: RefreshTokenArgument) -> RefreshTokenDomainResult:
        refresh_token_dto = await self.repo.get_refresh_token(user_id=argument.user_id)
        digital_profile_dto = await self.digital_profile_repo.refresh(
            refresh_token=refresh_token_dto.refresh_token,
        )
        repo_output = await self.repo.login(
            user_data=LoginRepoInput(
                email=digital_profile_dto.email,
                first_name=digital_profile_dto.first_name,
                last_name=digital_profile_dto.last_name,
                patronymic=digital_profile_dto.patronymic,
                tn_id=digital_profile_dto.tn_id,
                phone=digital_profile_dto.phone,
                position=digital_profile_dto.position,
                expires_at=digital_profile_dto.exp,
                refresh_token=digital_profile_dto.refresh_token,
            ),
        )
        await self.repo.update_session_status_refreshed(session_id=refresh_token_dto.session_id)
        return RefreshTokenDomainResult(
            data=RefreshTokenDomainResultDTO(
                session_token=repo_output.session_token,
                expires_at=repo_output.expires_at,
            ),
            events=[UserTokenRefreshedDomainEvent(email=repo_output.email, user_id=repo_output.user_id)],
            message=f'Успешно обновлен токен пользователя user_id: {repo_output.user_id} email: {repo_output.email}',
        )
