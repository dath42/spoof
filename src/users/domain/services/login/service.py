from src.shared_kernel.domain.services import AbstractDomainService
from src.users.application.repo.dto import LoginRepoInput
from src.users.domain.events.user_logged_in import UserLoggedInDomainEvent
from src.users.domain.repo import DigitalProfileAbstractRepo, UsersAbstractRepo
from src.users.domain.services.login.argument import LoginArgument
from src.users.domain.services.login.result import LoginDomainResult, LoginDomainResultDTO


class LoginDomainService(AbstractDomainService[UsersAbstractRepo]):
    def __init__(
        self,
        repo: UsersAbstractRepo,
        digital_profile_repo: DigitalProfileAbstractRepo,
    ) -> None:
        self.digital_profile_repo = digital_profile_repo
        super().__init__(repo=repo)

    async def execute(self, argument: LoginArgument) -> LoginDomainResult:
        digital_profile_dto = await self.digital_profile_repo.login(
            code=argument.code,
            redirect_uri=argument.redirect_uri,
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
        return LoginDomainResult(
            data=LoginDomainResultDTO(session_token=repo_output.session_token, expires_at=repo_output.expires_at),
            events=[UserLoggedInDomainEvent(email=repo_output.email, user_id=repo_output.user_id)],
            message=f'Успешно авторизован пользователь user_id: {repo_output.user_id} email: {repo_output.email}',
        )
