from src.shared_kernel.domain.services import AbstractDomainService
from src.users.domain.events.user_created import UserCreatedDomainEvent
from src.users.domain.repo import PasswordHasherAbstractRepo, UsersAbstractRepo
from src.users.domain.services.create_superuser.argument import CreateSuperuserArgument
from src.users.domain.services.create_superuser.result import CreateSuperuserDomainResult


class CreateSuperuserDomainService(AbstractDomainService[UsersAbstractRepo]):
    def __init__(
        self,
        password_hasher_repo: PasswordHasherAbstractRepo,
        *args,
        **kwargs,
    ) -> None:
        super().__init__(*args, **kwargs)
        self.password_hasher_repo = password_hasher_repo

    async def execute(self, argument: CreateSuperuserArgument) -> CreateSuperuserDomainResult:
        password_hash = self.password_hasher_repo.hash(argument.password)
        user_id = await self.repo.create_superuser(email=argument.email, password_hash=password_hash)
        return CreateSuperuserDomainResult(
            events=[UserCreatedDomainEvent(email=argument.email, user_id=user_id)],
            message=f'Успешно добавлен администратор email:{argument.email}',
        )
